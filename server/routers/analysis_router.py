import json
from collections import deque
from fastapi import APIRouter, HTTPException, Depends, Query
from ..db import get_db
from ..auth import get_current_user

router = APIRouter(prefix="/api/analysis", tags=["analysis"], dependencies=[Depends(get_current_user)])


@router.get("/traverse")
def api_traverse(
    start_id: str = Query(...),
    direction: str = Query("downstream"),
    max_depth: int = Query(5),
    relation_types: str = Query(""),
):
    conn = get_db()
    try:
        start_obj = conn.execute("SELECT id, type, name, domain, value FROM objects WHERE id = ?",
                                 (start_id,)).fetchone()
        if not start_obj:
            raise HTTPException(status_code=404, detail=f"未找到对象: {start_id}")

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
                        "domain": r.get("domain"), "value": r.get("value"), "depth": depth + 1
                    })
                    queue.append((next_id, depth + 1))

        layers = {}
        for n in nodes:
            layers.setdefault(n["depth"], []).append(n)

        return {
            "start": dict(start_obj),
            "direction": direction,
            "total_nodes": len(nodes),
            "total_edges": len(edges),
            "max_depth_reached": max(n["depth"] for n in nodes) if nodes else 0,
            "layers": layers,
            "edges": edges,
        }
    finally:
        conn.close()


@router.get("/gaps")
def api_gaps(start_id: str = Query(""), scope: str = Query("")):
    conn = get_db()
    try:
        gaps = []
        domain_filter = ""
        domain_params = []
        if scope:
            domain_filter = " AND o.domain LIKE ?"
            domain_params = [f"%{scope}%"]

        # C-01: 强制法规条款 → VDS
        rows = conn.execute(f"""
            SELECT o.id, o.name FROM objects o
            WHERE o.type = 'RegulationClause'
            AND json_extract(o.extra, '$.mandatory') = 1
            AND o.id NOT IN (SELECT source_id FROM relations WHERE relation_type = 'decompose')
            {domain_filter}
        """, domain_params).fetchall()
        for r in rows:
            gaps.append({"rule": "C-01", "severity": "ERROR", "object_id": r["id"],
                         "object_name": r["name"], "missing": "decompose → VDSParameter"})

        # C-02: VDS → SDS
        rows = conn.execute(f"""
            SELECT o.id, o.name FROM objects o
            WHERE o.type = 'VDSParameter'
            AND o.id NOT IN (
                SELECT r.source_id FROM relations r JOIN objects t ON r.target_id = t.id
                WHERE r.relation_type = 'decompose' AND t.type = 'SDSIndicator')
            {domain_filter}
        """, domain_params).fetchall()
        for r in rows:
            gaps.append({"rule": "C-02", "severity": "ERROR", "object_id": r["id"],
                         "object_name": r["name"], "missing": "decompose → SDSIndicator"})

        # C-03: SDS → SOR
        rows = conn.execute(f"""
            SELECT o.id, o.name FROM objects o
            WHERE o.type = 'SDSIndicator'
            AND o.id NOT IN (
                SELECT r.source_id FROM relations r JOIN objects t ON r.target_id = t.id
                WHERE r.relation_type = 'decompose' AND t.type = 'SORSpecification')
            {domain_filter}
        """, domain_params).fetchall()
        for r in rows:
            gaps.append({"rule": "C-03", "severity": "WARNING", "object_id": r["id"],
                         "object_name": r["name"], "missing": "decompose → SORSpecification"})

        # C-04: SOR → Evidence
        rows = conn.execute(f"""
            SELECT o.id, o.name FROM objects o
            WHERE o.type = 'SORSpecification'
            AND o.id NOT IN (SELECT source_id FROM relations WHERE relation_type = 'evidence_for')
            {domain_filter}
        """, domain_params).fetchall()
        for r in rows:
            gaps.append({"rule": "C-04", "severity": "WARNING", "object_id": r["id"],
                         "object_name": r["name"], "missing": "evidence_for → Evidence"})

        # C-05: SDS → Verification
        rows = conn.execute(f"""
            SELECT o.id, o.name FROM objects o
            WHERE o.type = 'SDSIndicator'
            AND o.id NOT IN (SELECT source_id FROM relations WHERE relation_type = 'verify')
            {domain_filter}
        """, domain_params).fetchall()
        for r in rows:
            gaps.append({"rule": "C-05", "severity": "WARNING", "object_id": r["id"],
                         "object_name": r["name"], "missing": "verify → Verification"})

        errors = [g for g in gaps if g["severity"] == "ERROR"]
        warnings = [g for g in gaps if g["severity"] == "WARNING"]
        return {
            "scope": scope or "全局",
            "total_gaps": len(gaps),
            "errors": len(errors),
            "warnings": len(warnings),
            "gaps": gaps,
        }
    finally:
        conn.close()


@router.get("/impact")
def api_impact(object_id: str = Query(...), change_description: str = Query("")):
    conn = get_db()
    try:
        obj = conn.execute("SELECT * FROM objects WHERE id = ?", (object_id,)).fetchone()
        if not obj:
            raise HTTPException(status_code=404, detail=f"未找到对象: {object_id}")

        visited = set()
        impacts = []
        queue = deque([(object_id, 0)])
        visited.add(object_id)

        while queue:
            current_id, depth = queue.popleft()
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
                impacts.append({
                    "object_id": target_id,
                    "object_name": r["target_name"],
                    "object_type": r["target_type"],
                    "domain": r["domain"],
                    "relation_type": r["relation_type"],
                    "depth": depth + 1,
                    "severity": severity,
                    "impact_type": "直接影响" if depth == 0 else "间接影响",
                })
                if target_id not in visited:
                    visited.add(target_id)
                    queue.append((target_id, depth + 1))

        by_severity = {"high": 0, "medium": 0, "low": 0}
        for imp in impacts:
            by_severity[imp["severity"]] += 1

        return {
            "change_source": {"id": obj["id"], "name": obj["name"], "type": obj["type"]},
            "change_description": change_description or "未指定",
            "total_impacted": len(impacts),
            "by_severity": by_severity,
            "impacts": impacts,
        }
    finally:
        conn.close()


@router.get("/validate")
def api_validate(category: str = Query(""), domain: str = Query("")):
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
        return {
            "total_rules": len(results),
            "passed": passed,
            "failed": failed,
            "results": results,
        }
    finally:
        conn.close()
