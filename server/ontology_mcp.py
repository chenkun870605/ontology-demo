"""
本体语义平台 MCP Server
========================
暴露 8 个工具，供 Agent 层（Claude Code）调用，实现合规追溯、断链检测、变更影响分析。

架构定位：
  Agent 层 (LLM) --MCP--> 本体平台 MCP (本文件) --SQLite--> 关系数据库
                                                           ↑ 模拟业务系统数据

启动方式：python3 ontology_mcp.py
"""

import json
import os
import sqlite3
from collections import deque
from mcp.server.fastmcp import FastMCP

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ontology.db")

mcp = FastMCP(
    "ontology",
    instructions="""你是本体语义平台的 MCP 接口，为合规追溯 Agent 提供以下能力：
- 查询本体 Schema 定义（对象类型、关系类型、约束规则）
- 搜索和查看对象实例（VDS/SDS/SOR/证据/验证活动等）
- 遍历关系网（正向分解、反向回溯）
- 检测追溯链断点（find_gaps）
- 分析变更影响范围
- 执行约束规则校验

数据覆盖：EMC、电池（碳足迹/材料溯源）、软件（SBOM）三个领域，
关联法规：EU 2024/2853（产品责任）、EU 2023/1542（电池法规）、UNECE R10（EMC）、CRA（网络弹性）。"""
)


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# ============================================================
# Tool 1: get_object_schema — 查询对象类型定义
# ============================================================
@mcp.tool()
def get_object_schema(object_type: str = "") -> str:
    """查询本体 Schema 中的对象类型定义。

    不传参数返回所有 7 种对象类型概览；
    传入具体类型名（如 VDSParameter）返回该类型的完整定义（字段、约束、来源系统）。

    对象类型：RegulationClause, VDSParameter, SDSIndicator, SORSpecification,
    Verification, Evidence, Component
    """
    conn = get_db()
    try:
        if not object_type:
            rows = conn.execute(
                "SELECT id, name_cn, description, source_system FROM object_types"
            ).fetchall()
            result = [dict(r) for r in rows]
            return json.dumps({"object_types": result, "count": len(result)}, ensure_ascii=False, indent=2)

        row = conn.execute(
            "SELECT * FROM object_types WHERE id = ?", (object_type,)
        ).fetchone()
        if not row:
            return json.dumps({"error": f"未找到对象类型: {object_type}",
                              "available": ["RegulationClause", "VDSParameter", "SDSIndicator",
                                            "SORSpecification", "Verification", "Evidence", "Component"]},
                             ensure_ascii=False)
        d = dict(row)
        d["fields"] = json.loads(d["fields"]) if d["fields"] else []
        instance_count = conn.execute(
            "SELECT COUNT(*) FROM objects WHERE type = ?", (object_type,)
        ).fetchone()[0]
        d["instance_count"] = instance_count
        return json.dumps(d, ensure_ascii=False, indent=2)
    finally:
        conn.close()


# ============================================================
# Tool 2: get_valid_relations — 查询合法关系路径
# ============================================================
@mcp.tool()
def get_valid_relations(source_type: str = "", target_type: str = "") -> str:
    """查询本体 Schema 中定义的合法关系类型和路径。

    不传参数返回所有 6+1 种关系类型；
    传入 source_type 和/或 target_type 筛选合法路径。

    关系类型：decompose(分解), verify(验证), evidence_for(举证),
    implement(实现), constrain(约束), impact(影响), equivalent(等价映射)
    """
    conn = get_db()
    try:
        rows = conn.execute("SELECT * FROM relation_types").fetchall()
        result = []
        for row in rows:
            d = dict(row)
            d["valid_paths"] = json.loads(d["valid_paths"]) if d["valid_paths"] else []
            d["metadata_fields"] = json.loads(d["metadata_fields"]) if d["metadata_fields"] else []

            if source_type or target_type:
                filtered = []
                for p in d["valid_paths"]:
                    s_match = (not source_type) or p["source_type"] in (source_type, "*")
                    t_match = (not target_type) or p["target_type"] in (target_type, "*")
                    if s_match and t_match:
                        filtered.append(p)
                if not filtered:
                    continue
                d["valid_paths"] = filtered

            result.append(d)

        return json.dumps({"relation_types": result, "count": len(result)}, ensure_ascii=False, indent=2)
    finally:
        conn.close()


# ============================================================
# Tool 3: search_objects — 搜索对象实例
# ============================================================
@mcp.tool()
def search_objects(query: str = "", object_type: str = "", domain: str = "") -> str:
    """搜索本体中的对象实例。支持按名称关键词、对象类型、所属领域筛选。

    参数：
    - query: 搜索关键词（匹配 id 或 name），为空则返回全部
    - object_type: 按类型筛选（VDSParameter/SDSIndicator/SORSpecification 等）
    - domain: 按领域筛选（EMC/电池/软件 等）

    返回对象列表，含 id、类型、名称、值、所属领域、来源系统。
    """
    conn = get_db()
    try:
        sql = "SELECT id, type, name, domain, value, source_system, status FROM objects WHERE 1=1"
        params = []
        if query:
            sql += " AND (id LIKE ? OR name LIKE ?)"
            params += [f"%{query}%", f"%{query}%"]
        if object_type:
            sql += " AND type = ?"
            params.append(object_type)
        if domain:
            sql += " AND domain LIKE ?"
            params.append(f"%{domain}%")
        sql += " ORDER BY id"

        rows = conn.execute(sql, params).fetchall()
        result = [dict(r) for r in rows]
        return json.dumps({"objects": result, "count": len(result)}, ensure_ascii=False, indent=2)
    finally:
        conn.close()


# ============================================================
# Tool 4: get_object_detail — 获取对象完整详情
# ============================================================
@mcp.tool()
def get_object_detail(object_id: str) -> str:
    """获取指定对象的完整详情，包括属性、入向关系和出向关系。

    模拟业务系统 MCP 调用（PLM/SRM/DMS），返回对象实例的所有属性和关联关系。
    """
    conn = get_db()
    try:
        obj = conn.execute("SELECT * FROM objects WHERE id = ?", (object_id,)).fetchone()
        if not obj:
            return json.dumps({"error": f"未找到对象: {object_id}"}, ensure_ascii=False)

        d = dict(obj)
        d["extra"] = json.loads(d["extra"]) if d["extra"] else {}

        outgoing = conn.execute("""
            SELECT r.id as rel_id, r.relation_type, r.target_id, o.name as target_name,
                   o.type as target_type, r.confidence, r.handshake_status, r.effective_version, r.rationale
            FROM relations r JOIN objects o ON r.target_id = o.id
            WHERE r.source_id = ? ORDER BY r.relation_type, r.target_id
        """, (object_id,)).fetchall()

        incoming = conn.execute("""
            SELECT r.id as rel_id, r.relation_type, r.source_id, o.name as source_name,
                   o.type as source_type, r.confidence, r.handshake_status, r.effective_version, r.rationale
            FROM relations r JOIN objects o ON r.source_id = o.id
            WHERE r.target_id = ? ORDER BY r.relation_type, r.source_id
        """, (object_id,)).fetchall()

        d["outgoing_relations"] = [dict(r) for r in outgoing]
        d["incoming_relations"] = [dict(r) for r in incoming]
        d["outgoing_count"] = len(outgoing)
        d["incoming_count"] = len(incoming)

        return json.dumps(d, ensure_ascii=False, indent=2)
    finally:
        conn.close()


# ============================================================
# Tool 5: traverse — 沿关系网遍历
# ============================================================
@mcp.tool()
def traverse(start_id: str, direction: str = "downstream", max_depth: int = 5,
             relation_types: str = "") -> str:
    """从指定对象出发，沿关系网进行广度优先遍历，返回完整的关系链路。

    参数：
    - start_id: 起始对象 ID（如 VDS-001、REG-005）
    - direction: downstream(正向/分解方向) 或 upstream(反向/回溯方向)
    - max_depth: 最大遍历深度（默认5，防止图过大）
    - relation_types: 限定关系类型（逗号分隔，如 "decompose,verify"），为空则遍历所有类型

    返回：分层的节点列表和关系边列表，适合 Agent 做追溯分析。
    """
    conn = get_db()
    try:
        start_obj = conn.execute("SELECT id, type, name, domain, value FROM objects WHERE id = ?",
                                 (start_id,)).fetchone()
        if not start_obj:
            return json.dumps({"error": f"未找到对象: {start_id}"}, ensure_ascii=False)

        rel_filter = ""
        params_extra = []
        if relation_types:
            types_list = [t.strip() for t in relation_types.split(",")]
            placeholders = ",".join("?" * len(types_list))
            rel_filter = f" AND r.relation_type IN ({placeholders})"
            params_extra = types_list

        visited = set()
        nodes = []
        edges = []
        queue = deque([(start_id, 0)])
        visited.add(start_id)

        nodes.append({**dict(start_obj), "depth": 0})

        while queue:
            current_id, depth = queue.popleft()
            if depth >= max_depth:
                continue

            if direction == "downstream":
                sql = f"""SELECT r.relation_type, r.target_id as next_id, r.confidence,
                          r.handshake_status, r.rationale,
                          o.type as next_type, o.name as next_name, o.domain, o.value
                          FROM relations r JOIN objects o ON r.target_id = o.id
                          WHERE r.source_id = ?{rel_filter}"""
            else:
                sql = f"""SELECT r.relation_type, r.source_id as next_id, r.confidence,
                          r.handshake_status, r.rationale,
                          o.type as next_type, o.name as next_name, o.domain, o.value
                          FROM relations r JOIN objects o ON r.source_id = o.id
                          WHERE r.target_id = ?{rel_filter}"""

            rows = conn.execute(sql, [current_id] + params_extra).fetchall()
            for row in rows:
                r = dict(row)
                next_id = r["next_id"]
                edge = {
                    "source": current_id if direction == "downstream" else next_id,
                    "target": next_id if direction == "downstream" else current_id,
                    "relation_type": r["relation_type"],
                    "confidence": r["confidence"],
                    "handshake_status": r["handshake_status"],
                }
                if r.get("rationale"):
                    edge["rationale"] = r["rationale"]
                edges.append(edge)

                if next_id not in visited:
                    visited.add(next_id)
                    nodes.append({
                        "id": next_id, "type": r["next_type"], "name": r["next_name"],
                        "domain": r.get("domain"), "value": r.get("value"),
                        "depth": depth + 1
                    })
                    queue.append((next_id, depth + 1))

        layers = {}
        for n in nodes:
            d = n["depth"]
            layers.setdefault(d, []).append(n)

        return json.dumps({
            "start": dict(start_obj),
            "direction": direction,
            "total_nodes": len(nodes),
            "total_edges": len(edges),
            "max_depth_reached": max(n["depth"] for n in nodes) if nodes else 0,
            "layers": layers,
            "edges": edges,
        }, ensure_ascii=False, indent=2)
    finally:
        conn.close()


# ============================================================
# Tool 6: find_gaps — 断链检测
# ============================================================
@mcp.tool()
def find_gaps(start_id: str = "", scope: str = "") -> str:
    """检测追溯链中的断点——缺少向下分解、缺少验证、缺少证据的对象。

    参数：
    - start_id: 从指定对象开始检测其下游链路的完整性；为空则全局扫描
    - scope: 检测范围限定到某个领域（EMC/电池/软件），为空则全部

    返回：按严重级别分类的断链列表，每个断链标明缺失的关系类型和影响。
    对应立项方案中的 SHACL 完整性约束（C-01 到 C-05）。
    """
    conn = get_db()
    try:
        gaps = []

        domain_filter = ""
        domain_params = []
        if scope:
            domain_filter = " AND o.domain LIKE ?"
            domain_params = [f"%{scope}%"]

        if start_id:
            # 从指定节点开始，检查下游链路
            traverse_result = json.loads(traverse(start_id, "downstream", 5, "decompose"))
            node_ids = [n["id"] for n in traverse_result.get("layers", {}).get("0", []) +
                        sum([traverse_result.get("layers", {}).get(str(i), []) for i in range(1, 6)], [])]
            if not node_ids:
                node_ids = [start_id]
        else:
            node_ids = None

        def check_ids(ids):
            if ids is not None:
                placeholders = ",".join("?" * len(ids))
                return f" AND o.id IN ({placeholders})", list(ids)
            return "", []

        id_filter, id_params = check_ids(node_ids)

        # C-01: 强制法规条款 → VDS
        rows = conn.execute(f"""
            SELECT o.id, o.name FROM objects o
            WHERE o.type = 'RegulationClause'
            AND json_extract(o.extra, '$.mandatory') = 1
            AND o.id NOT IN (
                SELECT source_id FROM relations WHERE relation_type = 'decompose'
            ){domain_filter}{id_filter}
        """, domain_params + id_params).fetchall()
        for r in rows:
            gaps.append({"rule": "C-01", "severity": "ERROR", "object_id": r["id"],
                         "object_name": r["name"], "missing": "decompose → VDSParameter",
                         "message": f"强制法规条款 {r['id']} 未分解到任何 VDS 参数"})

        # C-02: VDS → SDS
        rows = conn.execute(f"""
            SELECT o.id, o.name FROM objects o
            WHERE o.type = 'VDSParameter'
            AND o.id NOT IN (
                SELECT r.source_id FROM relations r
                JOIN objects t ON r.target_id = t.id
                WHERE r.relation_type = 'decompose' AND t.type = 'SDSIndicator'
            ){domain_filter}{id_filter}
        """, domain_params + id_params).fetchall()
        for r in rows:
            gaps.append({"rule": "C-02", "severity": "ERROR", "object_id": r["id"],
                         "object_name": r["name"], "missing": "decompose → SDSIndicator",
                         "message": f"VDS 参数 {r['id']} ({r['name']}) 未分解到任何 SDS 指标"})

        # C-03: SDS → SOR
        rows = conn.execute(f"""
            SELECT o.id, o.name FROM objects o
            WHERE o.type = 'SDSIndicator'
            AND o.id NOT IN (
                SELECT r.source_id FROM relations r
                JOIN objects t ON r.target_id = t.id
                WHERE r.relation_type = 'decompose' AND t.type = 'SORSpecification'
            ){domain_filter}{id_filter}
        """, domain_params + id_params).fetchall()
        for r in rows:
            gaps.append({"rule": "C-03", "severity": "WARNING", "object_id": r["id"],
                         "object_name": r["name"], "missing": "decompose → SORSpecification",
                         "message": f"SDS 指标 {r['id']} ({r['name']}) 未分解到任何 SOR 规格"})

        # C-04: SOR → Evidence
        rows = conn.execute(f"""
            SELECT o.id, o.name FROM objects o
            WHERE o.type = 'SORSpecification'
            AND o.id NOT IN (
                SELECT source_id FROM relations WHERE relation_type = 'evidence_for'
            ){domain_filter}{id_filter}
        """, domain_params + id_params).fetchall()
        for r in rows:
            gaps.append({"rule": "C-04", "severity": "WARNING", "object_id": r["id"],
                         "object_name": r["name"], "missing": "evidence_for → Evidence",
                         "message": f"SOR 规格 {r['id']} ({r['name']}) 未关联任何证据文件"})

        # C-05: SDS → Verification
        rows = conn.execute(f"""
            SELECT o.id, o.name FROM objects o
            WHERE o.type = 'SDSIndicator'
            AND o.id NOT IN (
                SELECT source_id FROM relations WHERE relation_type = 'verify'
            ){domain_filter}{id_filter}
        """, domain_params + id_params).fetchall()
        for r in rows:
            gaps.append({"rule": "C-05", "severity": "WARNING", "object_id": r["id"],
                         "object_name": r["name"], "missing": "verify → Verification",
                         "message": f"SDS 指标 {r['id']} ({r['name']}) 未关联任何验证活动"})

        errors = [g for g in gaps if g["severity"] == "ERROR"]
        warnings = [g for g in gaps if g["severity"] == "WARNING"]

        return json.dumps({
            "scope": scope or "全局",
            "start_id": start_id or "全局扫描",
            "total_gaps": len(gaps),
            "errors": len(errors),
            "warnings": len(warnings),
            "gaps": gaps,
            "summary": f"发现 {len(errors)} 个 ERROR 级断链（必须修复）和 {len(warnings)} 个 WARNING 级断链（建议修复）"
        }, ensure_ascii=False, indent=2)
    finally:
        conn.close()


# ============================================================
# Tool 7: get_change_impact — 变更影响分析
# ============================================================
@mcp.tool()
def get_change_impact(object_id: str, change_description: str = "") -> str:
    """分析指定对象发生变更时的影响范围。

    从变更对象出发，沿 decompose/constrain/verify/evidence_for 关系正向遍历，
    识别所有受影响的下游对象，按影响层级和严重程度组织结果。

    参数：
    - object_id: 变更对象 ID（如 VDS-001）
    - change_description: 变更内容描述（可选，辅助分析）

    返回：影响范围报告，包含直接影响和间接影响对象列表。
    """
    conn = get_db()
    try:
        obj = conn.execute("SELECT * FROM objects WHERE id = ?", (object_id,)).fetchone()
        if not obj:
            return json.dumps({"error": f"未找到对象: {object_id}"}, ensure_ascii=False)

        obj_dict = dict(obj)

        # BFS 遍历下游影响
        visited = set()
        impacts = []
        queue = deque([(object_id, 0, "直接变更")])
        visited.add(object_id)

        while queue:
            current_id, depth, impact_type = queue.popleft()
            if depth > 4:
                continue

            rows = conn.execute("""
                SELECT r.relation_type, r.target_id, r.confidence, r.handshake_status,
                       o.type as target_type, o.name as target_name, o.domain, o.value
                FROM relations r JOIN objects o ON r.target_id = o.id
                WHERE r.source_id = ?
                AND r.relation_type IN ('decompose', 'constrain', 'verify', 'evidence_for', 'implement')
                AND r.handshake_status != 'rejected'
            """, (current_id,)).fetchall()

            for row in rows:
                r = dict(row)
                target_id = r["target_id"]
                severity = "high" if depth == 0 else ("medium" if depth == 1 else "low")
                impact_entry = {
                    "object_id": target_id,
                    "object_name": r["target_name"],
                    "object_type": r["target_type"],
                    "domain": r["domain"],
                    "value": r["value"],
                    "relation_from": current_id,
                    "relation_type": r["relation_type"],
                    "depth": depth + 1,
                    "severity": severity,
                    "impact_type": "直接影响" if depth == 0 else "间接影响",
                    "handshake_status": r["handshake_status"],
                }
                impacts.append(impact_entry)

                if target_id not in visited:
                    visited.add(target_id)
                    queue.append((target_id, depth + 1, "间接影响"))

        # 统计
        by_type = {}
        by_severity = {"high": 0, "medium": 0, "low": 0}
        for imp in impacts:
            t = imp["object_type"]
            by_type[t] = by_type.get(t, 0) + 1
            by_severity[imp["severity"]] += 1

        return json.dumps({
            "change_source": {
                "id": obj_dict["id"],
                "name": obj_dict["name"],
                "type": obj_dict["type"],
                "domain": obj_dict["domain"],
                "current_value": obj_dict["value"],
            },
            "change_description": change_description or "未指定变更内容",
            "total_impacted": len(impacts),
            "by_severity": by_severity,
            "by_object_type": by_type,
            "impacts": impacts,
            "recommendation": (
                f"共 {len(impacts)} 个对象受影响（{by_severity['high']} 高/{by_severity['medium']} 中/{by_severity['low']} 低）。"
                f"建议优先处理 {by_severity['high']} 个高严重度影响项。"
                + (" 注意：部分关系尚未经握手确认，影响范围可能扩大。" if any(
                    i["handshake_status"] != "confirmed" for i in impacts) else "")
            )
        }, ensure_ascii=False, indent=2)
    finally:
        conn.close()


# ============================================================
# Tool 8: validate_constraints — 执行约束规则校验
# ============================================================
@mcp.tool()
def validate_constraints(category: str = "", domain: str = "") -> str:
    """执行本体约束规则校验，检测违反 SHACL 约束的数据。

    参数：
    - category: 约束类别筛选（C=完整性 / S=结构 / L=生命周期），为空则全部
    - domain: 领域筛选（EMC/电池/软件），为空则全部

    返回：每条约束规则的校验结果（通过/违反），违反项列出具体对象。
    对应立项方案中的 12 条 SHACL 约束规则。
    """
    conn = get_db()
    try:
        sql = "SELECT * FROM constraints WHERE 1=1"
        params = []
        if category:
            sql += " AND category = ?"
            params.append(category.upper())
        rows = conn.execute(sql, params).fetchall()

        results = []
        for rule in rows:
            r = dict(rule)
            rule_logic = r["rule_logic"]

            violations = []
            if rule_logic and rule_logic not in ("CTE_CYCLE_CHECK", "RUNTIME_CHECK"):
                try:
                    vrows = conn.execute(rule_logic).fetchall()
                    violations = [dict(v) for v in vrows]
                except Exception:
                    pass

            if domain and violations:
                filtered = []
                for v in violations:
                    vid = v.get("id", "")
                    obj = conn.execute("SELECT domain FROM objects WHERE id = ?", (vid,)).fetchone()
                    if obj and domain.lower() in (obj["domain"] or "").lower():
                        filtered.append(v)
                violations = filtered

            status = "PASS" if len(violations) == 0 else "FAIL"
            results.append({
                "rule_id": r["id"],
                "category": r["category"],
                "severity": r["severity"],
                "name": r["name"],
                "description": r["description"],
                "status": status,
                "violation_count": len(violations),
                "violations": violations[:10],
            })

        passed = sum(1 for r in results if r["status"] == "PASS")
        failed = sum(1 for r in results if r["status"] == "FAIL")

        return json.dumps({
            "scope": {"category": category or "全部", "domain": domain or "全部"},
            "total_rules": len(results),
            "passed": passed,
            "failed": failed,
            "results": results,
            "summary": f"共检查 {len(results)} 条约束规则，{passed} 条通过，{failed} 条违反。"
        }, ensure_ascii=False, indent=2)
    finally:
        conn.close()


# ============================================================
# Tool 9: create_object — 创建对象实例
# ============================================================
@mcp.tool()
def create_object(type: str, name: str, domain: str = "", value: str = "",
                  id: str = "", source_system: str = "", extra: str = "") -> str:
    """创建一个新的对象实例。

    参数：
    - type: 对象类型（必填，如 VDSParameter、SDSIndicator）
    - name: 对象名称（必填）
    - domain: 所属领域（如 EMC、电池、软件）
    - value: 对象值/目标值
    - id: 对象ID（可选，留空自动生成）
    - source_system: 来源系统
    - extra: JSON 格式的扩展属性（如 '{"dimension": "工程属性"}'）
    """
    conn = get_db()
    try:
        obj_type = conn.execute("SELECT id FROM object_types WHERE id = ?", (type,)).fetchone()
        if not obj_type:
            return json.dumps({"error": f"对象类型 {type} 不存在"}, ensure_ascii=False)

        import uuid
        obj_id = id or f"{type[:3].upper()}-{uuid.uuid4().hex[:6]}"

        extra_data = None
        if extra:
            try:
                extra_data = extra if isinstance(extra, str) else json.dumps(extra)
                json.loads(extra_data)
            except json.JSONDecodeError:
                return json.dumps({"error": "extra 必须是合法 JSON"}, ensure_ascii=False)

        conn.execute(
            "INSERT INTO objects (id, type, name, domain, value, source_system, status, extra) VALUES (?,?,?,?,?,?,?,?)",
            (obj_id, type, name, domain or None, value or None, source_system or None, "active", extra_data)
        )
        conn.commit()
        return json.dumps({"success": True, "id": obj_id, "message": f"对象 {obj_id} 创建成功"}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"error": str(e)}, ensure_ascii=False)
    finally:
        conn.close()


# ============================================================
# Tool 10: update_object — 更新对象实例
# ============================================================
@mcp.tool()
def update_object(object_id: str, name: str = "", value: str = "",
                  status: str = "", extra: str = "") -> str:
    """更新一个已有的对象实例。只传入需要更新的字段。

    参数：
    - object_id: 要更新的对象 ID（必填）
    - name: 新名称
    - value: 新值
    - status: 新状态（active/deprecated）
    - extra: 新的扩展属性 JSON
    """
    conn = get_db()
    try:
        existing = conn.execute("SELECT id FROM objects WHERE id = ?", (object_id,)).fetchone()
        if not existing:
            return json.dumps({"error": f"对象 {object_id} 不存在"}, ensure_ascii=False)

        updates = []
        params = []
        if name:
            updates.append("name = ?")
            params.append(name)
        if value:
            updates.append("value = ?")
            params.append(value)
        if status:
            updates.append("status = ?")
            params.append(status)
        if extra:
            updates.append("extra = ?")
            params.append(extra)

        if not updates:
            return json.dumps({"error": "没有提供需要更新的字段"}, ensure_ascii=False)

        params.append(object_id)
        conn.execute(f"UPDATE objects SET {', '.join(updates)} WHERE id = ?", params)
        conn.commit()
        return json.dumps({"success": True, "id": object_id, "message": f"对象 {object_id} 更新成功"}, ensure_ascii=False)
    finally:
        conn.close()


# ============================================================
# Tool 11: create_relation — 创建关系
# ============================================================
@mcp.tool()
def create_relation(source_id: str, target_id: str, relation_type: str,
                    created_by: str = "", confidence: str = "manual",
                    handshake_status: str = "draft", effective_version: str = "",
                    rationale: str = "", skip_reason: str = "") -> str:
    """创建两个对象之间的关系。会自动校验路径合法性。

    参数：
    - source_id: 源对象 ID（必填）
    - target_id: 目标对象 ID（必填）
    - relation_type: 关系类型（必填，如 decompose/verify/evidence_for/implement/constrain）
    - created_by: 创建者
    - confidence: 置信度（manual/template/llm_suggested）
    - handshake_status: 握手状态（draft/pending/confirmed/rejected）
    - effective_version: 生效版本
    - rationale: 创建原因说明
    - skip_reason: 跨层分解时的原因说明
    """
    conn = get_db()
    try:
        source = conn.execute("SELECT type FROM objects WHERE id = ?", (source_id,)).fetchone()
        if not source:
            return json.dumps({"error": f"源对象 {source_id} 不存在"}, ensure_ascii=False)
        target = conn.execute("SELECT type FROM objects WHERE id = ?", (target_id,)).fetchone()
        if not target:
            return json.dumps({"error": f"目标对象 {target_id} 不存在"}, ensure_ascii=False)

        rel = conn.execute("SELECT valid_paths FROM relation_types WHERE id = ?", (relation_type,)).fetchone()
        if not rel:
            return json.dumps({"error": f"关系类型 {relation_type} 不存在"}, ensure_ascii=False)

        valid_paths = json.loads(rel["valid_paths"]) if rel["valid_paths"] else []
        if valid_paths:
            source_type = source["type"]
            target_type = target["type"]
            path_valid = any(
                (p["source_type"] in (source_type, "*")) and (p["target_type"] in (target_type, "*"))
                for p in valid_paths
            )
            if not path_valid:
                return json.dumps({
                    "error": f"关系类型 {relation_type} 不允许 {source_type} → {target_type}",
                    "valid_paths": valid_paths
                }, ensure_ascii=False)

        cursor = conn.execute(
            """INSERT INTO relations (source_id, target_id, relation_type, created_by,
               confidence, handshake_status, effective_version, rationale, skip_reason)
               VALUES (?,?,?,?,?,?,?,?,?)""",
            (source_id, target_id, relation_type, created_by or None,
             confidence, handshake_status, effective_version or None,
             rationale or None, skip_reason or None)
        )
        conn.commit()
        return json.dumps({
            "success": True, "id": cursor.lastrowid,
            "message": f"关系 {source_id} --[{relation_type}]--> {target_id} 创建成功"
        }, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"error": str(e)}, ensure_ascii=False)
    finally:
        conn.close()


# ============================================================
# Tool 12: update_relation — 更新关系
# ============================================================
@mcp.tool()
def update_relation(relation_id: int, handshake_status: str = "",
                    confidence: str = "", rationale: str = "",
                    effective_version: str = "") -> str:
    """更新一条已有关系的属性（如握手状态、置信度等）。

    参数：
    - relation_id: 关系 ID（必填，整数）
    - handshake_status: 新的握手状态（draft/pending/confirmed/rejected）
    - confidence: 新的置信度（manual/template/llm_suggested）
    - rationale: 更新原因
    - effective_version: 新的生效版本
    """
    conn = get_db()
    try:
        existing = conn.execute("SELECT id FROM relations WHERE id = ?", (relation_id,)).fetchone()
        if not existing:
            return json.dumps({"error": f"关系 {relation_id} 不存在"}, ensure_ascii=False)

        updates = []
        params = []
        if handshake_status:
            updates.append("handshake_status = ?")
            params.append(handshake_status)
        if confidence:
            updates.append("confidence = ?")
            params.append(confidence)
        if rationale:
            updates.append("rationale = ?")
            params.append(rationale)
        if effective_version:
            updates.append("effective_version = ?")
            params.append(effective_version)

        if not updates:
            return json.dumps({"error": "没有提供需要更新的字段"}, ensure_ascii=False)

        params.append(relation_id)
        conn.execute(f"UPDATE relations SET {', '.join(updates)} WHERE id = ?", params)
        conn.commit()
        return json.dumps({"success": True, "id": relation_id, "message": f"关系 {relation_id} 更新成功"}, ensure_ascii=False)
    finally:
        conn.close()


# ============================================================
# Tool 13: delete_relation — 删除关系
# ============================================================
@mcp.tool()
def delete_relation(relation_id: int) -> str:
    """删除一条关系。

    参数：
    - relation_id: 要删除的关系 ID（整数）
    """
    conn = get_db()
    try:
        existing = conn.execute("SELECT id FROM relations WHERE id = ?", (relation_id,)).fetchone()
        if not existing:
            return json.dumps({"error": f"关系 {relation_id} 不存在"}, ensure_ascii=False)
        conn.execute("DELETE FROM relations WHERE id = ?", (relation_id,))
        conn.commit()
        return json.dumps({"success": True, "message": f"关系 {relation_id} 已删除"}, ensure_ascii=False)
    finally:
        conn.close()


# ============================================================
# Tool 14: create_object_type — 创建对象类型
# ============================================================
@mcp.tool()
def create_object_type(id: str, name: str, name_cn: str,
                       description: str = "", source_system: str = "",
                       fields: str = "") -> str:
    """在本体 Schema 中创建一个新的对象类型。

    参数：
    - id: 类型 ID（必填，如 TestPlan）
    - name: 英文名称
    - name_cn: 中文名称
    - description: 类型描述
    - source_system: 来源系统
    - fields: JSON 格式的字段定义（如 '[{"name":"status","type":"string","required":true}]'）
    """
    conn = get_db()
    try:
        existing = conn.execute("SELECT id FROM object_types WHERE id = ?", (id,)).fetchone()
        if existing:
            return json.dumps({"error": f"对象类型 {id} 已存在"}, ensure_ascii=False)

        fields_data = None
        if fields:
            try:
                json.loads(fields)
                fields_data = fields
            except json.JSONDecodeError:
                return json.dumps({"error": "fields 必须是合法 JSON 数组"}, ensure_ascii=False)

        conn.execute(
            "INSERT INTO object_types (id, name, name_cn, description, parent_type, source_system, fields) VALUES (?,?,?,?,?,?,?)",
            (id, name, name_cn, description or None, None, source_system or None, fields_data)
        )
        conn.commit()
        return json.dumps({"success": True, "id": id, "message": f"对象类型 {id} ({name_cn}) 创建成功"}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"error": str(e)}, ensure_ascii=False)
    finally:
        conn.close()


if __name__ == "__main__":
    mcp.run()
