"""
种子数据初始化 —— 从业务场景构建本体数据库
运行: python3 seed_data.py
"""

import sqlite3
import json
import os
import bcrypt

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ontology.db")


def create_tables(cur):
    cur.executescript("""
    -- Schema 定义层
    CREATE TABLE IF NOT EXISTS object_types (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        name_cn TEXT NOT NULL,
        description TEXT,
        parent_type TEXT,
        source_system TEXT,
        fields TEXT  -- JSON: [{name, type, required, description}]
    );

    CREATE TABLE IF NOT EXISTS relation_types (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        name_cn TEXT NOT NULL,
        description TEXT,
        valid_paths TEXT,   -- JSON: [{source_type, target_type}]
        cardinality TEXT,
        metadata_fields TEXT -- JSON: 关系特有的元数据字段
    );

    CREATE TABLE IF NOT EXISTS constraints (
        id TEXT PRIMARY KEY,
        category TEXT NOT NULL,  -- C(完整性) / S(结构) / L(生命周期)
        severity TEXT NOT NULL,  -- ERROR / WARNING
        name TEXT NOT NULL,
        description TEXT,
        rule_logic TEXT          -- 可执行的规则描述
    );

    -- 实例层
    CREATE TABLE IF NOT EXISTS objects (
        id TEXT PRIMARY KEY,
        type TEXT NOT NULL,
        name TEXT NOT NULL,
        domain TEXT,
        value TEXT,
        source_system TEXT,
        status TEXT DEFAULT 'active',
        extra TEXT,  -- JSON: 类型特有的属性
        FOREIGN KEY (type) REFERENCES object_types(id)
    );

    CREATE TABLE IF NOT EXISTS relations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        source_id TEXT NOT NULL,
        target_id TEXT NOT NULL,
        relation_type TEXT NOT NULL,
        created_by TEXT,
        confidence TEXT DEFAULT 'manual',  -- manual / template / llm_suggested
        handshake_status TEXT DEFAULT 'draft',  -- draft / pending / confirmed / rejected
        effective_version TEXT,
        rationale TEXT,
        skip_reason TEXT,  -- 跨层分解时必填
        FOREIGN KEY (source_id) REFERENCES objects(id),
        FOREIGN KEY (target_id) REFERENCES objects(id),
        FOREIGN KEY (relation_type) REFERENCES relation_types(id)
    );

    CREATE INDEX IF NOT EXISTS idx_relations_source ON relations(source_id);
    CREATE INDEX IF NOT EXISTS idx_relations_target ON relations(target_id);
    CREATE INDEX IF NOT EXISTS idx_relations_type ON relations(relation_type);
    CREATE INDEX IF NOT EXISTS idx_objects_type ON objects(type);
    CREATE INDEX IF NOT EXISTS idx_objects_domain ON objects(domain);

    -- 用户表
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        hashed_password TEXT NOT NULL,
        role TEXT DEFAULT 'admin'
    );
    """)


def seed_object_types(cur):
    types = [
        ("RegulationClause", "RegulationClause", "法规条款",
         "法规中的具体条款要求，如 EU 2024/2853 的各条款", None, "法规管理系统",
         json.dumps([
             {"name": "regulation", "type": "string", "required": True, "description": "所属法规编号"},
             {"name": "article", "type": "string", "required": True, "description": "条款编号"},
             {"name": "mandatory", "type": "boolean", "required": True, "description": "是否强制"},
             {"name": "effective_date", "type": "date", "required": False, "description": "生效日期"},
         ])),
        ("VDSParameter", "VDSParameter", "整车设计参数",
         "Vehicle Design Specification，整车级设计规格参数，33个二级领域", None, "PLM",
         json.dumps([
             {"name": "value", "type": "string", "required": True, "description": "目标值/限值"},
             {"name": "domain", "type": "string", "required": True, "description": "所属领域(EMC/电池/软件等)"},
             {"name": "dimension", "type": "string", "required": False, "description": "属性维度"},
         ])),
        ("SDSIndicator", "SDSIndicator", "系统设计指标",
         "System Design Specification，从VDS分解到子系统/零部件的设计指标", None, "PLM",
         json.dumps([
             {"name": "value", "type": "string", "required": True, "description": "指标值"},
             {"name": "domain", "type": "string", "required": True, "description": "所属领域"},
             {"name": "dimension", "type": "string", "required": False, "description": "属性维度"},
         ])),
        ("SORSpecification", "SORSpecification", "供应商规格",
         "Supplier Operation Requirement，供应商需交付的具体产品/服务规格", None, "SRM",
         json.dumps([
             {"name": "value", "type": "string", "required": True, "description": "规格值"},
             {"name": "domain", "type": "string", "required": True, "description": "所属领域"},
             {"name": "dimension", "type": "string", "required": False, "description": "属性维度"},
         ])),
        ("Verification", "Verification", "验证活动",
         "CAE仿真/DVP试验/台架测试等验证活动", None, "PLM/试验系统",
         json.dumps([
             {"name": "method", "type": "string", "required": True, "description": "验证方法(CAE/DVP/Bench)"},
             {"name": "status", "type": "string", "required": True, "description": "验证状态"},
             {"name": "result", "type": "string", "required": False, "description": "验证结果"},
         ])),
        ("Evidence", "Evidence", "证据文件",
         "CoC证书/检测报告/审计报告等证据文件", None, "SRM/DMS",
         json.dumps([
             {"name": "evidence_type", "type": "string", "required": True, "description": "证据类型(CoC/TestReport/AuditReport)"},
             {"name": "file_ref", "type": "string", "required": False, "description": "文件引用"},
             {"name": "valid_until", "type": "date", "required": False, "description": "有效期"},
         ])),
        ("Component", "Component", "零部件",
         "物理零部件实例", None, "PLM",
         json.dumps([
             {"name": "part_number", "type": "string", "required": True, "description": "零件号"},
             {"name": "supplier", "type": "string", "required": False, "description": "供应商"},
         ])),
    ]
    cur.executemany(
        "INSERT OR REPLACE INTO object_types VALUES (?,?,?,?,?,?,?)", types
    )


def seed_relation_types(cur):
    types = [
        ("decompose", "decompose", "分解",
         "上层规格向下分解到下层规格。法规→VDS→SDS→SOR，允许跨层但需注明原因",
         json.dumps([
             {"source_type": "RegulationClause", "target_type": "VDSParameter"},
             {"source_type": "VDSParameter", "target_type": "SDSIndicator"},
             {"source_type": "SDSIndicator", "target_type": "SORSpecification"},
             {"source_type": "RegulationClause", "target_type": "SDSIndicator"},
             {"source_type": "VDSParameter", "target_type": "SORSpecification"},
         ]),
         "1:N",
         json.dumps(["weight", "skip_reason"])),

        ("verify", "verify", "验证",
         "设计指标/零件规格通过验证活动进行验证",
         json.dumps([
             {"source_type": "SDSIndicator", "target_type": "Verification"},
             {"source_type": "SORSpecification", "target_type": "Verification"},
         ]),
         "1:N",
         json.dumps(["verification_method"])),

        ("evidence_for", "evidence_for", "举证",
         "零件规格/验证活动的证据文件",
         json.dumps([
             {"source_type": "SORSpecification", "target_type": "Evidence"},
             {"source_type": "Verification", "target_type": "Evidence"},
             {"source_type": "RegulationClause", "target_type": "Evidence"},
         ]),
         "N:M",
         json.dumps(["coverage"])),

        ("implement", "implement", "实现",
         "零件规格由具体零部件实现",
         json.dumps([
             {"source_type": "SORSpecification", "target_type": "Component"},
         ]),
         "N:M",
         json.dumps(["allocation_type"])),

        ("constrain", "constrain", "约束",
         "同层对象间的相互约束关系",
         json.dumps([
             {"source_type": "SDSIndicator", "target_type": "SDSIndicator"},
             {"source_type": "SORSpecification", "target_type": "SORSpecification"},
         ]),
         "N:M",
         json.dumps(["constraint_type"])),

        ("impact", "impact", "影响传播",
         "变更影响传播关系，用于变更影响分析",
         json.dumps([
             {"source_type": "*", "target_type": "*"},
         ]),
         "N:M",
         json.dumps(["severity", "propagation_rule"])),

        ("equivalent", "equivalent", "等价映射",
         "跨系统语义等价映射（翻译词典），不参与追溯遍历",
         json.dumps([
             {"source_type": "*", "target_type": "*"},
         ]),
         "1:1",
         json.dumps(["mapping_note"])),
    ]
    cur.executemany(
        "INSERT OR REPLACE INTO relation_types VALUES (?,?,?,?,?,?,?)", types
    )


def seed_constraints(cur):
    constraints = [
        ("C-01", "C", "ERROR", "法规→VDS 分解必须存在",
         "mandatory 法规条款必须至少有 1 条 decompose 到 VDS",
         "SELECT id FROM objects WHERE type='RegulationClause' AND json_extract(extra,'$.mandatory')=1 AND id NOT IN (SELECT source_id FROM relations WHERE relation_type='decompose')"),
        ("C-02", "C", "ERROR", "VDS→SDS 分解必须存在",
         "VDS 参数必须至少有 1 条 decompose 到 SDS",
         "SELECT id FROM objects WHERE type='VDSParameter' AND id NOT IN (SELECT source_id FROM relations WHERE relation_type='decompose' AND target_id IN (SELECT id FROM objects WHERE type='SDSIndicator'))"),
        ("C-03", "C", "WARNING", "SDS→SOR 分解应存在",
         "SDS 指标应至少有 1 条 decompose 到 SOR",
         "SELECT id FROM objects WHERE type='SDSIndicator' AND id NOT IN (SELECT source_id FROM relations WHERE relation_type='decompose' AND target_id IN (SELECT id FROM objects WHERE type='SORSpecification'))"),
        ("C-04", "C", "WARNING", "SOR 应关联证据",
         "SOR 应至少有 1 条 evidence_for 关联证据",
         "SELECT id FROM objects WHERE type='SORSpecification' AND id NOT IN (SELECT source_id FROM relations WHERE relation_type='evidence_for')"),
        ("C-05", "C", "WARNING", "SDS 应关联验证活动",
         "SDS 应至少有 1 条 verify 关联验证活动",
         "SELECT id FROM objects WHERE type='SDSIndicator' AND id NOT IN (SELECT source_id FROM relations WHERE relation_type='verify')"),
        ("S-01", "S", "ERROR", "分解链禁止成环",
         "decompose 关系构成的图必须是 DAG（有向无环图）",
         "CTE_CYCLE_CHECK"),
        ("S-02", "S", "WARNING", "跨层分解须注明原因",
         "decompose 跨层时 skip_reason 必填",
         "SELECT id FROM relations WHERE relation_type='decompose' AND skip_reason IS NOT NULL AND skip_reason='' "),
        ("S-03", "S", "WARNING", "等价关系必须对称",
         "equivalent 关系 A→B 存在时 B→A 也必须存在",
         "SELECT r1.id FROM relations r1 WHERE r1.relation_type='equivalent' AND NOT EXISTS (SELECT 1 FROM relations r2 WHERE r2.source_id=r1.target_id AND r2.target_id=r1.source_id AND r2.relation_type='equivalent')"),
        ("L-01", "L", "ERROR", "LLM 推荐须人工确认",
         "confidence=llm_suggested 的关系不能直接进入 confirmed",
         "SELECT id FROM relations WHERE confidence='llm_suggested' AND handshake_status='confirmed'"),
        ("L-02", "L", "WARNING", "草稿关系不参与影响分析",
         "handshake_status=draft 的关系不参与变更影响分析",
         "RUNTIME_CHECK"),
        ("L-03", "L", "WARNING", "废弃对象的关系标记为 inactive",
         "status=deprecated 的对象关联的关系应标记为 inactive",
         "SELECT r.id FROM relations r JOIN objects o ON r.source_id=o.id OR r.target_id=o.id WHERE o.status='deprecated' AND r.handshake_status NOT IN ('inactive','rejected')"),
        ("L-04", "L", "WARNING", "关系版本一致性",
         "同一 effective_version 内的关系应通过同一次握手确认",
         "RUNTIME_CHECK"),
    ]
    cur.executemany(
        "INSERT OR REPLACE INTO constraints VALUES (?,?,?,?,?,?)", constraints
    )


def seed_objects(cur):
    # ---- 法规条款 ----
    regulations = [
        ("REG-001", "RegulationClause", "EU 2024/2853 Art.4 产品缺陷定义", None,
         "产品未提供消费者有权期待的安全性即为缺陷", "法规管理系统", "active",
         json.dumps({"regulation": "EU 2024/2853", "article": "Art.4", "mandatory": True, "effective_date": "2026-12-09"})),
        ("REG-002", "RegulationClause", "EU 2024/2853 Art.9 举证责任倒置", None,
         "制造商须自证产品无缺陷", "法规管理系统", "active",
         json.dumps({"regulation": "EU 2024/2853", "article": "Art.9", "mandatory": True, "effective_date": "2026-12-09"})),
        ("REG-003", "RegulationClause", "EU 2023/1542 Art.7 碳足迹声明", None,
         "电池需附碳足迹声明", "法规管理系统", "active",
         json.dumps({"regulation": "EU 2023/1542", "article": "Art.7", "mandatory": True, "effective_date": "2025-02-18"})),
        ("REG-004", "RegulationClause", "EU 2023/1542 Art.11 材料溯源", None,
         "关键原材料100%可追溯", "法规管理系统", "active",
         json.dumps({"regulation": "EU 2023/1542", "article": "Art.11", "mandatory": True, "effective_date": "2025-02-18"})),
        ("REG-005", "RegulationClause", "UNECE R10 EMC 整车认证", None,
         "整车电磁兼容性认证要求", "法规管理系统", "active",
         json.dumps({"regulation": "UNECE R10", "article": "Rev.6", "mandatory": True, "effective_date": "2024-01-01"})),
        ("REG-006", "RegulationClause", "CRA 网络弹性法 软件安全", None,
         "数字产品须满足网络安全基本要求", "法规管理系统", "active",
         json.dumps({"regulation": "EU CRA", "article": "Art.6", "mandatory": True, "effective_date": "2027-12-01"})),
    ]

    # ---- VDS 参数 (from mock data) ----
    vds = [
        ("VDS-001", "VDSParameter", "EMC 辐射发射限值", "EMC", "≤60 dBμV/m @10m", "PLM", "active",
         json.dumps({"dimension": "工程属性"})),
        ("VDS-002", "VDSParameter", "EMC 传导发射限值", "EMC", "≤66 dBμV (150kHz-30MHz)", "PLM", "active",
         json.dumps({"dimension": "工程属性"})),
        ("VDS-003", "VDSParameter", "ESD 抗扰度等级", "EMC", "±8kV 接触 / ±15kV 空气", "PLM", "active",
         json.dumps({"dimension": "工程属性"})),
        ("VDS-004", "VDSParameter", "浪涌抗扰度", "EMC", "±2kV 差模 / ±4kV 共模", "PLM", "active",
         json.dumps({"dimension": "工程属性"})),
        ("VDS-005", "VDSParameter", "BCI 大电流注入限值", "EMC", "200mA (1-400MHz)", "PLM", "active",
         json.dumps({"dimension": "工程属性"})),
        ("VDS-006", "VDSParameter", "电池模组碳足迹上限", "电池", "≤65 kgCO₂e/kWh", "PLM", "active",
         json.dumps({"dimension": "碳足迹"})),
        ("VDS-007", "VDSParameter", "钴含量溯源要求", "电池", "100% 产地可追溯", "PLM", "active",
         json.dumps({"dimension": "材料溯源"})),
        ("VDS-008", "VDSParameter", "整车 SBOM 覆盖率", "软件", "≥95% 组件覆盖", "PLM", "active",
         json.dumps({"dimension": "SBOM"})),
    ]

    # ---- SDS 指标 ----
    sds = [
        ("SDS-001", "SDSIndicator", "屏蔽效能", "EMC", "≥40dB @30MHz-1GHz", "PLM", "active",
         json.dumps({"dimension": "工程属性"})),
        ("SDS-002", "SDSIndicator", "滤波器插入损耗", "EMC", "≥30dB @150kHz-30MHz", "PLM", "active",
         json.dumps({"dimension": "工程属性"})),
        ("SDS-003", "SDSIndicator", "线束布线间距", "EMC", "高低压线束间距≥100mm", "PLM", "active",
         json.dumps({"dimension": "工程属性"})),
        ("SDS-004", "SDSIndicator", "接地阻抗", "EMC", "≤2.5mΩ", "PLM", "active",
         json.dumps({"dimension": "工程属性"})),
        ("SDS-005", "SDSIndicator", "ESD 防护器件响应时间", "EMC", "≤1ns", "PLM", "active",
         json.dumps({"dimension": "工程属性"})),
        ("SDS-006", "SDSIndicator", "浪涌钳位电压", "EMC", "≤40V @Ipp=100A", "PLM", "active",
         json.dumps({"dimension": "工程属性"})),
        ("SDS-007", "SDSIndicator", "BCI 注入点衰减", "EMC", "≥20dB @200mA", "PLM", "active",
         json.dumps({"dimension": "工程属性"})),
        ("SDS-008", "SDSIndicator", "正极材料碳排放", "电池", "≤25 kgCO₂e/kWh", "PLM", "active",
         json.dumps({"dimension": "碳足迹"})),
        ("SDS-009", "SDSIndicator", "钴原矿产地证明", "电池", "附供应商 CoC 证书", "PLM", "active",
         json.dumps({"dimension": "材料溯源"})),
        ("SDS-010", "SDSIndicator", "车载 ECU 固件清单", "软件", "含版本号+哈希值", "PLM", "active",
         json.dumps({"dimension": "SBOM"})),
        ("SDS-011", "SDSIndicator", "滤波器级联设计", "EMC", "二级 LC 滤波器", "PLM", "active",
         json.dumps({"dimension": "工程属性"})),
        ("SDS-012", "SDSIndicator", "连接器屏蔽设计", "EMC", "360° 屏蔽连接", "PLM", "active",
         json.dumps({"dimension": "工程属性"})),
    ]

    # ---- SOR 规格 ----
    sor = [
        ("SOR-001", "SORSpecification", "导电密封条电阻", "EMC", "≤50mΩ/cm", "SRM", "active",
         json.dumps({"dimension": "工程属性"})),
        ("SOR-002", "SORSpecification", "屏蔽材料导电率", "EMC", "≥5.8×10⁷ S/m (铜)", "SRM", "active",
         json.dumps({"dimension": "工程属性"})),
        ("SOR-003", "SORSpecification", "滤波器截止频率", "EMC", "100kHz ±10%", "SRM", "active",
         json.dumps({"dimension": "工程属性"})),
        ("SOR-004", "SORSpecification", "共模电感量", "EMC", "10mH ±15%", "SRM", "active",
         json.dumps({"dimension": "工程属性"})),
        ("SOR-005", "SORSpecification", "X2 安规电容", "EMC", "470nF/310VAC", "SRM", "active",
         json.dumps({"dimension": "工程属性"})),
        ("SOR-006", "SORSpecification", "线束屏蔽层编织密度", "EMC", "≥85%", "SRM", "active",
         json.dumps({"dimension": "工程属性"})),
        ("SOR-007", "SORSpecification", "接地螺栓扭矩", "EMC", "8±1 N·m", "SRM", "active",
         json.dumps({"dimension": "工程属性"})),
        ("SOR-008", "SORSpecification", "星型垫圈规格", "EMC", "M6 锯齿型", "SRM", "active",
         json.dumps({"dimension": "工程属性"})),
        ("SOR-009", "SORSpecification", "TVS 管钳位电压", "EMC", "≤36V @Ipp=43A", "SRM", "active",
         json.dumps({"dimension": "工程属性"})),
        ("SOR-010", "SORSpecification", "MOV 通流容量", "EMC", "≥6500A @8/20μs", "SRM", "active",
         json.dumps({"dimension": "工程属性"})),
        ("SOR-011", "SORSpecification", "铁氧体磁珠阻抗", "EMC", "≥600Ω @100MHz", "SRM", "active",
         json.dumps({"dimension": "工程属性"})),
        ("SOR-012", "SORSpecification", "连接器接触阻抗", "EMC", "≤10mΩ", "SRM", "active",
         json.dumps({"dimension": "工程属性"})),
        ("SOR-013", "SORSpecification", "正极材料供应商碳报告", "电池", "ISO 14067 认证报告", "SRM", "active",
         json.dumps({"dimension": "碳足迹"})),
        ("SOR-014", "SORSpecification", "钴矿 OECD 尽职调查", "电池", "Step 1-5 完整报告", "SRM", "active",
         json.dumps({"dimension": "材料溯源"})),
        ("SOR-015", "SORSpecification", "ECU 固件签名证书", "软件", "X.509 v3 代码签名", "SRM", "active",
         json.dumps({"dimension": "SBOM"})),
        ("SOR-016", "SORSpecification", "开源组件许可证清单", "软件", "SPDX 格式输出", "SRM", "active",
         json.dumps({"dimension": "SBOM"})),
    ]

    # ---- Verification 验证活动 ----
    verifications = [
        ("VER-001", "Verification", "整车 EMC 辐射发射测试", "EMC", "PASS", "试验系统", "active",
         json.dumps({"method": "DVP", "status": "completed", "result": "≤58 dBμV/m, PASS"})),
        ("VER-002", "Verification", "屏蔽效能仿真分析", "EMC", "PASS", "PLM", "active",
         json.dumps({"method": "CAE", "status": "completed", "result": "42dB @800MHz, PASS"})),
        ("VER-003", "Verification", "滤波器插入损耗台架测试", "EMC", "PASS", "试验系统", "active",
         json.dumps({"method": "Bench", "status": "completed", "result": "32dB @1MHz, PASS"})),
        ("VER-004", "Verification", "ESD 抗扰度整车测试", "EMC", "PASS", "试验系统", "active",
         json.dumps({"method": "DVP", "status": "completed", "result": "±8kV 接触, PASS"})),
        ("VER-005", "Verification", "电池碳足迹第三方核查", "电池", "PENDING", "外部", "active",
         json.dumps({"method": "Audit", "status": "scheduled", "result": None})),
    ]

    # ---- Evidence 证据文件 ----
    evidences = [
        ("EVD-001", "Evidence", "EMC 辐射测试报告 TR-2026-001", "EMC", None, "DMS", "active",
         json.dumps({"evidence_type": "TestReport", "file_ref": "DMS://TR-2026-001.pdf", "valid_until": "2028-03-15"})),
        ("EVD-002", "Evidence", "屏蔽效能仿真报告 CAE-2026-012", "EMC", None, "PLM", "active",
         json.dumps({"evidence_type": "TestReport", "file_ref": "PLM://CAE-2026-012.pdf", "valid_until": "2027-12-31"})),
        ("EVD-003", "Evidence", "导电密封条 CoC 证书", "EMC", None, "SRM", "active",
         json.dumps({"evidence_type": "CoC", "file_ref": "SRM://CoC-Supplier-A-2026.pdf", "valid_until": "2027-06-30"})),
        ("EVD-004", "Evidence", "滤波器测试报告 TR-2026-005", "EMC", None, "DMS", "active",
         json.dumps({"evidence_type": "TestReport", "file_ref": "DMS://TR-2026-005.pdf", "valid_until": "2028-01-15"})),
        ("EVD-005", "Evidence", "ESD 防护测试报告", "EMC", None, "DMS", "active",
         json.dumps({"evidence_type": "TestReport", "file_ref": "DMS://TR-2026-008.pdf", "valid_until": "2028-02-28"})),
        ("EVD-006", "Evidence", "正极材料碳足迹报告", "电池", None, "SRM", "active",
         json.dumps({"evidence_type": "AuditReport", "file_ref": "SRM://Carbon-2026-Q1.pdf", "valid_until": "2027-03-31"})),
    ]

    # ---- Component 零部件 ----
    components = [
        ("CMP-001", "Component", "控制器铝合金外壳", "EMC", None, "PLM", "active",
         json.dumps({"part_number": "P-EMC-SHIELD-001", "supplier": "供应商A"})),
        ("CMP-002", "Component", "导电密封条总成", "EMC", None, "PLM", "active",
         json.dumps({"part_number": "P-EMC-SEAL-001", "supplier": "供应商A"})),
        ("CMP-003", "Component", "电源滤波器模块", "EMC", None, "PLM", "active",
         json.dumps({"part_number": "P-EMC-FILTER-001", "supplier": "供应商B"})),
        ("CMP-004", "Component", "高压线束总成", "EMC", None, "PLM", "active",
         json.dumps({"part_number": "P-EMC-HARNESS-001", "supplier": "供应商C"})),
        ("CMP-005", "Component", "NCM811 正极材料", "电池", None, "PLM", "active",
         json.dumps({"part_number": "P-BAT-CATHODE-001", "supplier": "供应商D"})),
    ]

    all_objects = regulations + vds + sds + sor + verifications + evidences + components
    cur.executemany(
        "INSERT OR REPLACE INTO objects VALUES (?,?,?,?,?,?,?,?)", all_objects
    )


def seed_relations(cur):
    relations = [
        # 法规 → VDS
        ("REG-005", "VDS-001", "decompose", "系统", "manual", "confirmed", "V2.1", "UNECE R10 要求整车 EMC 辐射合规", None),
        ("REG-005", "VDS-002", "decompose", "系统", "manual", "confirmed", "V2.1", "UNECE R10 要求整车 EMC 传导合规", None),
        ("REG-005", "VDS-003", "decompose", "系统", "manual", "confirmed", "V2.1", "UNECE R10 要求 ESD 抗扰度", None),
        ("REG-005", "VDS-004", "decompose", "系统", "manual", "confirmed", "V2.1", None, None),
        ("REG-005", "VDS-005", "decompose", "系统", "manual", "confirmed", "V2.1", None, None),
        ("REG-003", "VDS-006", "decompose", "系统", "manual", "confirmed", "V2.1", "EU 电池法规碳足迹要求", None),
        ("REG-004", "VDS-007", "decompose", "系统", "manual", "confirmed", "V2.1", "EU 电池法规材料溯源要求", None),
        ("REG-006", "VDS-008", "decompose", "系统", "manual", "confirmed", "V2.1", "CRA 网络弹性法 SBOM 要求", None),

        # VDS → SDS
        ("VDS-001", "SDS-001", "decompose", "张工", "manual", "confirmed", "V2.1", "辐射限值分解到屏蔽效能", None),
        ("VDS-001", "SDS-003", "decompose", "张工", "manual", "confirmed", "V2.1", "辐射限值分解到线束布线", None),
        ("VDS-001", "SDS-004", "decompose", "张工", "manual", "confirmed", "V2.1", "辐射限值分解到接地阻抗", None),
        ("VDS-001", "SDS-012", "decompose", "张工", "manual", "pending", "V2.2", "辐射限值分解到连接器屏蔽", None),
        ("VDS-002", "SDS-002", "decompose", "李工", "manual", "confirmed", "V2.1", "传导限值分解到滤波器", None),
        ("VDS-002", "SDS-011", "decompose", "李工", "template", "confirmed", "V2.1", "传导限值分解到级联滤波器", None),
        ("VDS-003", "SDS-005", "decompose", "王工", "template", "confirmed", "V2.0", "ESD 等级分解到防护器件", None),
        ("VDS-004", "SDS-006", "decompose", "王工", "manual", "confirmed", "V2.1", "浪涌分解到钳位电压", None),
        ("VDS-005", "SDS-007", "decompose", "张工", "manual", "confirmed", "V2.1", "BCI 分解到注入点衰减", None),
        ("VDS-006", "SDS-008", "decompose", "AI助手", "llm_suggested", "pending", "V2.2", "碳足迹分解到正极材料", None),
        ("VDS-007", "SDS-009", "decompose", "孙工", "manual", "rejected", "V2.2", "溯源要求分解到产地证明(被驳回:粒度不足)", None),
        ("VDS-008", "SDS-010", "decompose", "赵工", "manual", "confirmed", "V2.1", "SBOM 分解到固件清单", None),

        # SDS → SOR
        ("SDS-001", "SOR-001", "decompose", "李工", "template", "confirmed", "V2.1", "屏蔽效能→密封条电阻", None),
        ("SDS-001", "SOR-002", "decompose", "李工", "template", "confirmed", "V2.1", "屏蔽效能→材料导电率", None),
        ("SDS-002", "SOR-003", "decompose", "李工", "manual", "confirmed", "V2.1", "插入损耗→截止频率", None),
        ("SDS-002", "SOR-005", "decompose", "李工", "manual", "confirmed", "V2.1", "插入损耗→安规电容", None),
        ("SDS-003", "SOR-006", "decompose", "张工", "manual", "confirmed", "V2.1", "布线间距→编织密度", None),
        ("SDS-004", "SOR-007", "decompose", "张工", "manual", "confirmed", "V2.1", "接地阻抗→螺栓扭矩", None),
        ("SDS-004", "SOR-008", "decompose", "张工", "manual", "confirmed", "V2.1", "接地阻抗→垫圈规格", None),
        ("SDS-005", "SOR-009", "decompose", "王工", "manual", "confirmed", "V2.0", "ESD 防护→TVS 钳位", None),
        ("SDS-006", "SOR-010", "decompose", "王工", "manual", "pending", "V2.2", "浪涌钳位→MOV 通流", None),
        ("SDS-007", "SOR-011", "decompose", "张工", "manual", "confirmed", "V2.1", "BCI 衰减→磁珠阻抗", None),
        ("SDS-011", "SOR-004", "decompose", "李工", "template", "confirmed", "V2.1", "级联设计→共模电感", None),
        ("SDS-012", "SOR-012", "decompose", "张工", "manual", "pending", "V2.2", "连接器屏蔽→接触阻抗", None),
        ("SDS-008", "SOR-013", "decompose", "AI助手", "llm_suggested", "pending", "V2.2", "碳排放→供应商碳报告", None),
        ("SDS-009", "SOR-014", "decompose", "孙工", "manual", "pending", "V2.2", "产地证明→OECD 调查", None),
        ("SDS-010", "SOR-015", "decompose", "赵工", "manual", "confirmed", "V2.1", "固件清单→签名证书", None),
        ("SDS-010", "SOR-016", "decompose", "赵工", "manual", "confirmed", "V2.1", "固件清单→许可证清单", None),

        # verify 关系
        ("SDS-001", "VER-002", "verify", "张工", "manual", "confirmed", "V2.1", "屏蔽效能通过CAE仿真验证", None),
        ("SDS-002", "VER-003", "verify", "李工", "manual", "confirmed", "V2.1", "滤波器通过台架测试验证", None),
        ("SDS-005", "VER-004", "verify", "王工", "manual", "confirmed", "V2.0", "ESD 防护通过整车测试验证", None),

        # evidence_for 关系
        ("SOR-001", "EVD-003", "evidence_for", "供应商A", "manual", "confirmed", "V2.1", "密封条 CoC 证书", None),
        ("SOR-002", "EVD-003", "evidence_for", "供应商A", "manual", "confirmed", "V2.1", "材料 CoC 证书", None),
        ("VER-002", "EVD-002", "evidence_for", "张工", "manual", "confirmed", "V2.1", "仿真报告", None),
        ("VER-001", "EVD-001", "evidence_for", "测试组", "manual", "confirmed", "V2.1", "整车测试报告", None),
        ("VER-003", "EVD-004", "evidence_for", "李工", "manual", "confirmed", "V2.1", "滤波器测试报告", None),
        ("VER-004", "EVD-005", "evidence_for", "王工", "manual", "confirmed", "V2.0", "ESD 测试报告", None),
        ("SOR-013", "EVD-006", "evidence_for", "供应商D", "manual", "confirmed", "V2.2", "碳足迹报告", None),

        # implement 关系
        ("SOR-001", "CMP-002", "implement", "李工", "manual", "confirmed", "V2.1", "密封条电阻→密封条总成", None),
        ("SOR-002", "CMP-001", "implement", "李工", "manual", "confirmed", "V2.1", "材料导电率→铝合金外壳", None),
        ("SOR-003", "CMP-003", "implement", "李工", "manual", "confirmed", "V2.1", "截止频率→滤波器模块", None),
        ("SOR-006", "CMP-004", "implement", "张工", "manual", "confirmed", "V2.1", "编织密度→线束总成", None),

        # constrain 关系（同层约束）
        ("SDS-001", "SDS-003", "constrain", "张工", "manual", "confirmed", "V2.1", "屏蔽效能与线束布线相互约束", None),
        ("SDS-001", "SDS-004", "constrain", "张工", "manual", "confirmed", "V2.1", "屏蔽效能与接地阻抗相互约束", None),
    ]

    cur.executemany(
        """INSERT INTO relations (source_id, target_id, relation_type, created_by,
           confidence, handshake_status, effective_version, rationale, skip_reason)
           VALUES (?,?,?,?,?,?,?,?,?)""",
        relations
    )


def seed_users(cur):
    hashed = bcrypt.hashpw("admin123".encode(), bcrypt.gensalt()).decode()
    cur.execute(
        "INSERT OR REPLACE INTO users (username, hashed_password, role) VALUES (?,?,?)",
        ("admin", hashed, "admin")
    )


def main():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    create_tables(cur)
    seed_object_types(cur)
    seed_relation_types(cur)
    seed_constraints(cur)
    seed_objects(cur)
    seed_relations(cur)
    seed_users(cur)
    conn.commit()

    # 统计
    counts = {}
    for table in ["object_types", "relation_types", "constraints", "objects", "relations", "users"]:
        counts[table] = cur.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    conn.close()

    print(f"Database created: {DB_PATH}")
    for t, c in counts.items():
        print(f"  {t}: {c} rows")


if __name__ == "__main__":
    main()
