// ==================== VDS 参数 ====================
export const vdsParams = [
  { id: 'VDS-001', name: 'EMC 辐射发射限值', value: '≤60 dBμV/m @10m', domain: 'EMC', dimension: '工程属性' },
  { id: 'VDS-002', name: 'EMC 传导发射限值', value: '≤66 dBμV (150kHz-30MHz)', domain: 'EMC', dimension: '工程属性' },
  { id: 'VDS-003', name: 'ESD 抗扰度等级', value: '±8kV 接触 / ±15kV 空气', domain: 'EMC', dimension: '工程属性' },
  { id: 'VDS-004', name: '浪涌抗扰度', value: '±2kV 差模 / ±4kV 共模', domain: 'EMC', dimension: '工程属性' },
  { id: 'VDS-005', name: 'BCI 大电流注入限值', value: '200mA (1-400MHz)', domain: 'EMC', dimension: '工程属性' },
  { id: 'VDS-006', name: '电池模组碳足迹上限', value: '≤65 kgCO₂e/kWh', domain: '电池', dimension: '碳足迹' },
  { id: 'VDS-007', name: '钴含量溯源要求', value: '100% 产地可追溯', domain: '电池', dimension: '材料溯源' },
  { id: 'VDS-008', name: '整车 SBOM 覆盖率', value: '≥95% 组件覆盖', domain: '软件', dimension: 'SBOM' },
]

// ==================== SDS 指标 ====================
export const sdsIndicators = [
  { id: 'SDS-001', name: '屏蔽效能', value: '≥40dB @30MHz-1GHz', vdsRef: 'VDS-001', domain: 'EMC', dimension: '工程属性' },
  { id: 'SDS-002', name: '滤波器插入损耗', value: '≥30dB @150kHz-30MHz', vdsRef: 'VDS-002', domain: 'EMC', dimension: '工程属性' },
  { id: 'SDS-003', name: '线束布线间距', value: '高低压线束间距≥100mm', vdsRef: 'VDS-001', domain: 'EMC', dimension: '工程属性' },
  { id: 'SDS-004', name: '接地阻抗', value: '≤2.5mΩ', vdsRef: 'VDS-001', domain: 'EMC', dimension: '工程属性' },
  { id: 'SDS-005', name: 'ESD 防护器件响应时间', value: '≤1ns', vdsRef: 'VDS-003', domain: 'EMC', dimension: '工程属性' },
  { id: 'SDS-006', name: '浪涌钳位电压', value: '≤40V @Ipp=100A', vdsRef: 'VDS-004', domain: 'EMC', dimension: '工程属性' },
  { id: 'SDS-007', name: 'BCI 注入点衰减', value: '≥20dB @200mA', vdsRef: 'VDS-005', domain: 'EMC', dimension: '工程属性' },
  { id: 'SDS-008', name: '正极材料碳排放', value: '≤25 kgCO₂e/kWh', vdsRef: 'VDS-006', domain: '电池', dimension: '碳足迹' },
  { id: 'SDS-009', name: '钴原矿产地证明', value: '附供应商 CoC 证书', vdsRef: 'VDS-007', domain: '电池', dimension: '材料溯源' },
  { id: 'SDS-010', name: '车载 ECU 固件清单', value: '含版本号+哈希值', vdsRef: 'VDS-008', domain: '软件', dimension: 'SBOM' },
  { id: 'SDS-011', name: '滤波器级联设计', value: '二级 LC 滤波器', vdsRef: 'VDS-002', domain: 'EMC', dimension: '工程属性' },
  { id: 'SDS-012', name: '连接器屏蔽设计', value: '360° 屏蔽连接', vdsRef: 'VDS-001', domain: 'EMC', dimension: '工程属性' },
]

// ==================== SOR 规格 ====================
export const sorSpecs = [
  { id: 'SOR-001', name: '导电密封条电阻', value: '≤50mΩ/cm', sdsRef: 'SDS-001', domain: 'EMC', dimension: '工程属性' },
  { id: 'SOR-002', name: '屏蔽材料导电率', value: '≥5.8×10⁷ S/m (铜)', sdsRef: 'SDS-001', domain: 'EMC', dimension: '工程属性' },
  { id: 'SOR-003', name: '滤波器截止频率', value: '100kHz ±10%', sdsRef: 'SDS-002', domain: 'EMC', dimension: '工程属性' },
  { id: 'SOR-004', name: '共模电感量', value: '10mH ±15%', sdsRef: 'SDS-011', domain: 'EMC', dimension: '工程属性' },
  { id: 'SOR-005', name: 'X2 安规电容', value: '470nF/310VAC', sdsRef: 'SDS-002', domain: 'EMC', dimension: '工程属性' },
  { id: 'SOR-006', name: '线束屏蔽层编织密度', value: '≥85%', sdsRef: 'SDS-003', domain: 'EMC', dimension: '工程属性' },
  { id: 'SOR-007', name: '接地螺栓扭矩', value: '8±1 N·m', sdsRef: 'SDS-004', domain: 'EMC', dimension: '工程属性' },
  { id: 'SOR-008', name: '星型垫圈规格', value: 'M6 锯齿型', sdsRef: 'SDS-004', domain: 'EMC', dimension: '工程属性' },
  { id: 'SOR-009', name: 'TVS 管钳位电压', value: '≤36V @Ipp=43A', sdsRef: 'SDS-005', domain: 'EMC', dimension: '工程属性' },
  { id: 'SOR-010', name: 'MOV 通流容量', value: '≥6500A @8/20μs', sdsRef: 'SDS-006', domain: 'EMC', dimension: '工程属性' },
  { id: 'SOR-011', name: '铁氧体磁珠阻抗', value: '≥600Ω @100MHz', sdsRef: 'SDS-007', domain: 'EMC', dimension: '工程属性' },
  { id: 'SOR-012', name: '连接器接触阻抗', value: '≤10mΩ', sdsRef: 'SDS-012', domain: 'EMC', dimension: '工程属性' },
  { id: 'SOR-013', name: '正极材料供应商碳报告', value: 'ISO 14067 认证报告', sdsRef: 'SDS-008', domain: '电池', dimension: '碳足迹' },
  { id: 'SOR-014', name: '钴矿 OECD 尽职调查', value: 'Step 1-5 完整报告', sdsRef: 'SDS-009', domain: '电池', dimension: '材料溯源' },
  { id: 'SOR-015', name: 'ECU 固件签名证书', value: 'X.509 v3 代码签名', sdsRef: 'SDS-010', domain: '软件', dimension: 'SBOM' },
  { id: 'SOR-016', name: '开源组件许可证清单', value: 'SPDX 格式输出', sdsRef: 'SDS-010', domain: '软件', dimension: 'SBOM' },
]

// ==================== 映射关系（合并后用于属性映射页） ====================
export const mappingData = [
  { id: 1, vds: 'EMC 辐射发射限值', vdsId: 'VDS-001', sds: '屏蔽效能', sdsId: 'SDS-001', sor: '导电密封条电阻 ≤50mΩ/cm', sorId: 'SOR-001', dimension: '工程属性', status: 'confirmed', constraint: '辐射发射与屏蔽效能呈负相关，密封条电阻直接影响屏蔽完整性', history: '2026-01 初始映射 → 2026-03 增加导电率约束' },
  { id: 2, vds: 'EMC 辐射发射限值', vdsId: 'VDS-001', sds: '屏蔽效能', sdsId: 'SDS-001', sor: '屏蔽材料导电率 ≥5.8×10⁷S/m', sorId: 'SOR-002', dimension: '工程属性', status: 'confirmed', constraint: '导电率决定趋肤深度和屏蔽效能上限', history: '2026-01 初始映射' },
  { id: 3, vds: 'EMC 辐射发射限值', vdsId: 'VDS-001', sds: '线束布线间距', sdsId: 'SDS-003', sor: '线束屏蔽层编织密度 ≥85%', sorId: 'SOR-006', dimension: '工程属性', status: 'confirmed', constraint: '编织密度影响线束辐射耦合路径衰减', history: '2026-02 新增映射' },
  { id: 4, vds: 'EMC 辐射发射限值', vdsId: 'VDS-001', sds: '接地阻抗', sdsId: 'SDS-004', sor: '接地螺栓扭矩 8±1N·m', sorId: 'SOR-007', dimension: '工程属性', status: 'confirmed', constraint: '扭矩不足→接触阻抗增大→接地回路阻抗升高→辐射增加', history: '2026-01 初始映射' },
  { id: 5, vds: 'EMC 辐射发射限值', vdsId: 'VDS-001', sds: '连接器屏蔽设计', sdsId: 'SDS-012', sor: '连接器接触阻抗 ≤10mΩ', sorId: 'SOR-012', dimension: '工程属性', status: 'pending', constraint: '连接器是屏蔽体薄弱环节，接触阻抗决定泄漏量', history: '2026-03 待确认' },
  { id: 6, vds: 'EMC 传导发射限值', vdsId: 'VDS-002', sds: '滤波器插入损耗', sdsId: 'SDS-002', sor: '滤波器截止频率 100kHz±10%', sorId: 'SOR-003', dimension: '工程属性', status: 'confirmed', constraint: '截止频率决定滤波器有效频段', history: '2026-01 初始映射' },
  { id: 7, vds: 'EMC 传导发射限值', vdsId: 'VDS-002', sds: '滤波器插入损耗', sdsId: 'SDS-002', sor: 'X2 安规电容 470nF/310VAC', sorId: 'SOR-005', dimension: '工程属性', status: 'confirmed', constraint: '安规电容值影响差模滤波性能', history: '2026-01 初始映射' },
  { id: 8, vds: 'EMC 传导发射限值', vdsId: 'VDS-002', sds: '滤波器级联设计', sdsId: 'SDS-011', sor: '共模电感量 10mH±15%', sorId: 'SOR-004', dimension: '工程属性', status: 'confirmed', constraint: '电感量决定共模抑制比', history: '2026-02 映射更新' },
  { id: 9, vds: 'ESD 抗扰度等级', vdsId: 'VDS-003', sds: 'ESD 防护器件响应时间', sdsId: 'SDS-005', sor: 'TVS 管钳位电压 ≤36V', sorId: 'SOR-009', dimension: '工程属性', status: 'confirmed', constraint: '钳位电压需低于后级芯片耐压', history: '2026-01 初始映射' },
  { id: 10, vds: '浪涌抗扰度', vdsId: 'VDS-004', sds: '浪涌钳位电压', sdsId: 'SDS-006', sor: 'MOV 通流容量 ≥6500A', sorId: 'SOR-010', dimension: '工程属性', status: 'pending', constraint: '通流容量不足会导致MOV劣化失效', history: '2026-03 待供应商确认' },
  { id: 11, vds: 'BCI 大电流注入限值', vdsId: 'VDS-005', sds: 'BCI 注入点衰减', sdsId: 'SDS-007', sor: '铁氧体磁珠阻抗 ≥600Ω@100MHz', sorId: 'SOR-011', dimension: '工程属性', status: 'confirmed', constraint: '磁珠阻抗决定注入点高频衰减', history: '2026-01 初始映射' },
  { id: 12, vds: '电池模组碳足迹上限', vdsId: 'VDS-006', sds: '正极材料碳排放', sdsId: 'SDS-008', sor: '正极材料供应商碳报告', sorId: 'SOR-013', dimension: '碳足迹', status: 'confirmed', constraint: '正极材料占电池碳足迹60%以上', history: '2026-02 新增合规维度映射' },
  { id: 13, vds: '钴含量溯源要求', vdsId: 'VDS-007', sds: '钴原矿产地证明', sdsId: 'SDS-009', sor: '钴矿 OECD 尽职调查报告', sorId: 'SOR-014', dimension: '材料溯源', status: 'pending', constraint: 'EU 电池法规要求全链路材料溯源', history: '2026-03 新增，待供应商提交' },
  { id: 14, vds: '整车 SBOM 覆盖率', vdsId: 'VDS-008', sds: '车载 ECU 固件清单', sdsId: 'SDS-010', sor: 'ECU 固件签名证书', sorId: 'SOR-015', dimension: 'SBOM', status: 'confirmed', constraint: 'UNECE R156 要求 SBOM + 签名验证', history: '2026-01 初始映射' },
  { id: 15, vds: '整车 SBOM 覆盖率', vdsId: 'VDS-008', sds: '车载 ECU 固件清单', sdsId: 'SDS-010', sor: '开源组件许可证清单 SPDX', sorId: 'SOR-016', dimension: 'SBOM', status: 'missing', constraint: 'CRA 要求开源组件漏洞追溯', history: '2026-03 新增，尚无数据源' },
]

// ==================== 变更记录 ====================
export const changeRecords = [
  { id: 'CHG-001', content: 'EMC 辐射限值从 ≤60dBμV/m 调整为 ≤55dBμV/m', source: 'VDS-001', scope: '影响 4 个 SDS + 6 个 SOR', status: '已闭环', time: '2026-03-15', owner: '张工' },
  { id: 'CHG-002', content: '新增电池护照碳足迹追溯要求', source: 'VDS-006', scope: '新增 2 个 SDS + 3 个 SOR', status: '执行中', time: '2026-03-20', owner: '李工' },
  { id: 'CHG-003', content: 'ESD 抗扰度从 ±6kV 提升到 ±8kV', source: 'VDS-003', scope: '影响 1 个 SDS + 1 个 SOR', status: '已闭环', time: '2026-02-28', owner: '王工' },
  { id: 'CHG-004', content: 'SBOM 覆盖率要求从 90% 提升至 95%', source: 'VDS-008', scope: '影响 1 个 SDS + 2 个 SOR', status: '评审中', time: '2026-04-01', owner: '赵工' },
  { id: 'CHG-005', content: '钴含量溯源从抽检改为 100% 全追溯', source: 'VDS-007', scope: '影响 1 个 SDS + 1 个 SOR', status: '执行中', time: '2026-04-10', owner: '孙工' },
]

// ==================== 变更影响分析数据（按变更源组织） ====================
export const impactAnalysis = {
  'VDS-001': {
    source: { id: 'VDS-001', name: 'EMC 辐射发射限值', change: '从 ≤60dBμV/m 调整为 ≤55dBμV/m' },
    impacts: [
      { target: '屏蔽效能', targetId: 'SDS-001', level: 'SDS', type: '直接影响', severity: 'high', owner: '张工', status: '已调整', children: [
        { target: '导电密封条电阻', targetId: 'SOR-001', level: 'SOR', type: '规格收紧', severity: 'high', owner: '供应商A', status: '待确认' },
        { target: '屏蔽材料导电率', targetId: 'SOR-002', level: 'SOR', type: '规格收紧', severity: 'medium', owner: '供应商B', status: '已确认' },
      ]},
      { target: '线束布线间距', targetId: 'SDS-003', level: 'SDS', type: '直接影响', severity: 'high', owner: '线束组', status: '评审中', children: [
        { target: '线束屏蔽层编织密度', targetId: 'SOR-006', level: 'SOR', type: '规格收紧', severity: 'high', owner: '供应商C', status: '待确认' },
      ]},
      { target: '接地阻抗', targetId: 'SDS-004', level: 'SDS', type: '间接影响', severity: 'medium', owner: '结构组', status: '评估中', children: [
        { target: '接地螺栓扭矩', targetId: 'SOR-007', level: 'SOR', type: '复核', severity: 'low', owner: '供应商D', status: '无需变更' },
        { target: '星型垫圈规格', targetId: 'SOR-008', level: 'SOR', type: '复核', severity: 'low', owner: '供应商D', status: '无需变更' },
      ]},
      { target: '连接器屏蔽设计', targetId: 'SDS-012', level: 'SDS', type: '直接影响', severity: 'high', owner: '连接器组', status: '方案修改中', children: [
        { target: '连接器接触阻抗', targetId: 'SOR-012', level: 'SOR', type: '规格收紧', severity: 'high', owner: '供应商E', status: '待确认' },
      ]},
    ],
  },
  'VDS-006': {
    source: { id: 'VDS-006', name: '电池模组碳足迹上限', change: '新增 ≤65 kgCO₂e/kWh 要求' },
    impacts: [
      { target: '正极材料碳排放', targetId: 'SDS-008', level: 'SDS', type: '新增要求', severity: 'high', owner: '电池组', status: '数据收集中', children: [
        { target: '正极材料供应商碳报告', targetId: 'SOR-013', level: 'SOR', type: '新增', severity: 'high', owner: '供应商F', status: '已提交' },
      ]},
    ],
  },
  'VDS-008': {
    source: { id: 'VDS-008', name: '整车 SBOM 覆盖率', change: '覆盖率从 90% 提升至 95%' },
    impacts: [
      { target: '车载 ECU 固件清单', targetId: 'SDS-010', level: 'SDS', type: '直接影响', severity: 'medium', owner: '软件组', status: '更新中', children: [
        { target: 'ECU 固件签名证书', targetId: 'SOR-015', level: 'SOR', type: '范围扩展', severity: 'medium', owner: '安全组', status: '进行中' },
        { target: '开源组件许可证清单', targetId: 'SOR-016', level: 'SOR', type: '新增', severity: 'high', owner: '法务组', status: '缺失' },
      ]},
    ],
  },
}

// ==================== 合规追溯数据 ====================
export const complianceData = {
  batteryPassport: {
    name: '电池护照 (EU 2023/1542)',
    priority: 'P1',
    deadline: '2027-02-01',
    readiness: 42,
    dimensions: [
      { name: '材料溯源 — 钴', progress: 65, detail: 'VDS-007 → SDS-009 → SOR-014 (OECD 尽职调查)' },
      { name: '材料溯源 — 锂', progress: 50, detail: 'VDS → SDS → SOR 链路建设中' },
      { name: '材料溯源 — 镍', progress: 45, detail: '供应商数据收集中' },
      { name: '材料溯源 — 锰', progress: 30, detail: '尚未启动供应商对接' },
      { name: '材料溯源 — 石墨', progress: 20, detail: '天然石墨溯源难度大' },
      { name: '碳足迹', progress: 55, detail: 'VDS-006 → SDS-008 → SOR-013 (ISO 14067)' },
      { name: '回收含量', progress: 25, detail: '回收材料比例追溯链待建' },
      { name: '电池健康状态(SOH)', progress: 60, detail: 'BMS 数据接口已打通' },
    ],
    dataChain: [
      { vds: '钴含量溯源要求', sds: '钴原矿产地证明', sor: 'OECD 尽职调查 Step1-5', status: 'partial' },
      { vds: '电池模组碳足迹上限', sds: '正极材料碳排放', sor: 'ISO 14067 碳报告', status: 'partial' },
      { vds: '回收材料含量比例', sds: '再生钴/锂比例', sor: '供应商再生材料证书', status: 'missing' },
    ],
  },
  unece: {
    name: 'UNECE R155/R156 (网络安全)',
    priority: 'P0',
    deadline: '2024-07-01',
    readiness: 78,
    dimensions: [
      { name: 'CSMS 体系认证', progress: 95, detail: 'VTA 已通过' },
      { name: 'SUMS 软件更新管理', progress: 85, detail: 'OTA 流程已认证' },
      { name: 'SBOM 软件物料清单', progress: 70, detail: 'VDS-008 → SDS-010 → SOR-015/016' },
      { name: '漏洞监控与响应', progress: 60, detail: 'PSIRT 流程运行中' },
    ],
    dataChain: [
      { vds: '整车 SBOM 覆盖率', sds: '车载 ECU 固件清单', sor: 'ECU 固件签名证书', status: 'ok' },
      { vds: '整车 SBOM 覆盖率', sds: '车载 ECU 固件清单', sor: '开源组件许可证清单', status: 'missing' },
    ],
  },
  elv: {
    name: 'ELV 法规 (报废车辆)',
    priority: 'P2',
    deadline: '2027-07-01',
    readiness: 30,
    dimensions: [
      { name: '可回收率计算', progress: 45, detail: '材料分类数据部分就绪' },
      { name: '有害物质管控 (4+6)', progress: 55, detail: '铅/汞/镉/六价铬已覆盖' },
      { name: '拆解信息', progress: 20, detail: '拆解手册数字化进行中' },
      { name: '再生塑料含量', progress: 15, detail: '供应商数据缺失严重' },
    ],
    dataChain: [
      { vds: '整车可回收率', sds: '零部件材料分类', sor: '供应商材料声明(IMDS)', status: 'partial' },
      { vds: '有害物质限值', sds: '零部件有害物质含量', sor: '第三方检测报告', status: 'ok' },
    ],
  },
  gdprCra: {
    name: 'GDPR + CRA (数据与网络安全)',
    priority: 'P3',
    deadline: '持续合规',
    readiness: 55,
    dimensions: [
      { name: '车辆数据分类', progress: 70, detail: '个人数据 vs 非个人数据边界已定义' },
      { name: '数据处理同意管理', progress: 60, detail: 'HMI 同意流程已上线' },
      { name: '漏洞披露流程', progress: 50, detail: 'CRA 要求的 24h 通知机制建设中' },
      { name: '安全更新承诺', progress: 40, detail: '产品生命周期内安全更新策略制定中' },
    ],
    dataChain: [
      { vds: '车辆数据隐私等级', sds: '数据采集项清单', sor: '隐私影响评估(PIA)报告', status: 'partial' },
    ],
  },
}

// ==================== 覆盖率趋势数据 ====================
export const coverageTrend = {
  months: ['2026-01', '2026-02', '2026-03', '2026-04', '2026-05', '2026-06', '2026-07', '2026-08'],
  vdsToSds: [45, 52, 60, 68, 72, 76, 80, 82],
  sdsToSor: [20, 25, 28, 32, 36, 38, 42, 45],
}

// ==================== 合规雷达图数据 ====================
export const complianceRadar = {
  dimensions: ['工程属性', '材料溯源', '碳足迹', '再生含量', 'SBOM', '危险物质'],
  current: [82, 42, 55, 25, 70, 55],
  target: [95, 90, 85, 80, 95, 90],
}

// ==================== 术语表 ====================
export const glossaryData = [
  { id: 1, unified: 'EMC 辐射发射', rdTerm: '辐射骚扰', prodTerm: '辐射测试项', scmTerm: '辐射限值要求', definition: '设备在正常工作状态下，通过空间传播的电磁骚扰能量。根据 CISPR 25/GB/T 18655 标准，分为窄带和宽带两类测量。', relatedCount: 6, example: '整车辐射发射测试在 10m 法半电波暗室中进行，频率范围 150kHz-2.5GHz。' },
  { id: 2, unified: 'EMC 传导发射', rdTerm: '传导骚扰', prodTerm: '传导测试项', scmTerm: '传导限值要求', definition: '设备通过电源线、信号线等导体传播的电磁骚扰。根据 CISPR 25 标准，测量频率范围 150kHz-108MHz。', relatedCount: 5, example: '高压线束传导发射用 LISN（线路阻抗稳定网络）耦合测量。' },
  { id: 3, unified: 'ESD 静电放电', rdTerm: '静电抗扰度', prodTerm: 'ESD 防护', scmTerm: 'ESD 等级要求', definition: '不同静电电位的物体互相靠近或直接接触引起的电荷转移。整车级 ESD 测试按 ISO 10605 执行。', relatedCount: 3, example: '车门把手 ESD 测试：±8kV 接触放电，±15kV 空气放电。' },
  { id: 4, unified: '屏蔽效能(SE)', rdTerm: '屏蔽衰减', prodTerm: '屏蔽测试值', scmTerm: '屏蔽材料指标', definition: '屏蔽体对电磁波的衰减能力，以 dB 表示。SE = 20log(E₀/E₁)，包括反射损耗、吸收损耗和多次反射修正。', relatedCount: 4, example: '控制器铝合金外壳屏蔽效能要求 ≥40dB@30MHz-1GHz。' },
  { id: 5, unified: '滤波器插入损耗(IL)', rdTerm: '滤波器衰减', prodTerm: '滤波器性能', scmTerm: '滤波器规格', definition: '滤波器在特定频率上对信号的衰减量。IL = 20log(V_without/V_with)，是评价 EMC 滤波器性能的核心指标。', relatedCount: 4, example: '电源滤波器在 150kHz-30MHz 范围内插入损耗需 ≥30dB。' },
  { id: 6, unified: 'SBOM 软件物料清单', rdTerm: '软件成分清单', prodTerm: '固件版本表', scmTerm: '软件供应链清单', definition: '记录软件产品中所有组件（含开源组件）的标准化清单。格式遵循 SPDX 或 CycloneDX 标准，用于漏洞追溯和许可证合规。', relatedCount: 3, example: 'ECU 固件 SBOM 包含：组件名、版本号、许可证类型、已知漏洞 CVE。' },
  { id: 7, unified: '碳足迹', rdTerm: '生命周期碳排放', prodTerm: '碳排放量', scmTerm: '碳报告要求', definition: '产品从原材料开采到报废回收全生命周期的温室气体排放总量，以 kgCO₂e 为单位。电池碳足迹计算遵循 ISO 14067。', relatedCount: 3, example: '电池包碳足迹目标 ≤65 kgCO₂e/kWh，正极材料贡献约 60%。' },
  { id: 8, unified: '材料溯源', rdTerm: '原材料追溯', prodTerm: '物料批次追踪', scmTerm: '供应链溯源', definition: '对产品中关键原材料（如钴、锂、镍）从矿山到成品的全链路追溯能力。EU 电池法规要求关键矿物 100% 可追溯。', relatedCount: 4, example: '钴溯源链路：刚果(金)矿山 → 冶炼厂 → 正极材料厂 → 电芯厂 → 电池包。' },
  { id: 9, unified: 'VDS 整车设计规格', rdTerm: 'VDS', prodTerm: '整车需求', scmTerm: '整车技术要求', definition: 'Vehicle Design Specification，整车级设计规格，是从客户需求和法规要求分解而来的顶层技术指标体系。', relatedCount: 8, example: 'VDS 定义了 EMC 辐射限值 ≤60dBμV/m @10m 的整车级要求。' },
  { id: 10, unified: 'SDS 系统设计规格', rdTerm: 'SDS', prodTerm: '系统需求', scmTerm: '系统技术标准', definition: 'System Design Specification，系统级设计规格，是 VDS 分解到各子系统/零部件的设计指标。', relatedCount: 12, example: 'VDS 辐射限值分解为 SDS 屏蔽效能 ≥40dB + 接地阻抗 ≤2.5mΩ。' },
  { id: 11, unified: 'SOR 供应商运营要求', rdTerm: '供应商规格', prodTerm: '来料检验标准', scmTerm: 'SOR', definition: 'Supplier Operation Requirement，供应商运营要求，是 SDS 进一步细化到供应商需交付的具体产品/服务规格。', relatedCount: 16, example: 'SDS 屏蔽效能分解为 SOR 密封条电阻 ≤50mΩ/cm + 材料导电率 ≥5.8×10⁷S/m。' },
  { id: 12, unified: '白痴指数', rdTerm: '成本效率比', prodTerm: '原材料利用率', scmTerm: '成品/物料成本比', definition: '(Idiot Index) 成品价格 / 原材料成本，用于衡量制造流程中的增值效率。指数越高说明流程浪费越大。', relatedCount: 0, example: '火箭白痴指数约 50（原材料仅占售价 2%），SpaceX 将其降到 ~5。' },
  { id: 13, unified: '电池护照', rdTerm: '电池数字护照', prodTerm: '电池信息码', scmTerm: '电池合规数据包', definition: 'EU 电池法规 (2023/1542) 要求的数字化信息载体，记录电池的碳足迹、材料组成、回收信息、健康状态等。2027.02 起强制。', relatedCount: 5, example: '电池护照通过二维码/RFID 访问，包含静态数据（材料）和动态数据（SOH）。' },
  { id: 14, unified: 'OTA 空中升级', rdTerm: '远程升级', prodTerm: 'OTA 发布', scmTerm: 'OTA 合规要求', definition: 'Over-The-Air，通过无线网络远程更新车辆软件。UNECE R156 要求 OTA 全过程可追溯，包含 SBOM 变更记录。', relatedCount: 2, example: 'OTA 升级包需包含：版本号、变更日志、签名验证、回滚方案。' },
  { id: 15, unified: '本体(Ontology)', rdTerm: '知识图谱模型', prodTerm: '数据模型', scmTerm: '标准术语体系', definition: '对领域知识的形式化表示，定义概念、属性、关系和约束。本项目采用轻量级知识图谱（Neo4j）逐步演进到 OWL/RDF 本体。', relatedCount: 0, example: 'EMC 领域本体定义了「辐射发射」概念及其与「屏蔽效能」「接地阻抗」的关系。' },
]

// ==================== KPI 数据 ====================
export const kpiData = {
  vdsToSdsCoverage: 82,
  sdsToSorCoverage: 45,
  changeImpactTime: '2.5h',
  changeImpactBaseline: '5天',
  complianceReadiness: 65,
}

// ==================== 关系集成数据 ====================
export const integrationSources = [
  { id: 1, source: 'PLM 系统 BOM 关联', type: 'API 对接', format: '结构化字段', count: 48, status: 'done', time: '2026-03-01', desc: '自动抽取 PLM 内已有的父子/引用关系' },
  { id: 2, source: '工程师 Excel 映射表', type: '模板导入', format: 'VDS→SDS 分解表', count: 32, status: 'done', time: '2026-03-10', desc: '模板化导入，解析列映射后写入关系图' },
  { id: 3, source: 'MES 系统配置规则', type: '适配器对接', format: '质检项↔设计指标', count: 25, status: 'importing', time: '2026-04-05', desc: '映射为标准关系三元组 (subject, predicate, object)' },
  { id: 4, source: 'SRM 供应商规格表', type: 'API 对接', format: 'SOR 规格↔供应商', count: 18, status: 'pending', time: '-', desc: '从 SRM 门户抽取供应商规格与 SOR 的对应关系' },
  { id: 5, source: '历史变更单', type: '文本解析', format: '变更单受影响对象列表', count: 15, status: 'importing', time: '2026-04-12', desc: '解析变更单文本/字段，提取影响传导关系' },
  { id: 6, source: 'EMC 测试报告关联', type: '手动录入', format: '测试项↔VDS 参数', count: 12, status: 'done', time: '2026-02-20', desc: '测试工程师手动关联测试报告与 VDS 参数' },
]

// ==================== 关系新建数据 ====================
export const relationshipTemplates = [
  { id: 1, domain: 'EMC', name: 'EMC 辐射域标准分解', path: '辐射限值 → 屏蔽效能 → 材料导电率/密封条电阻', relationCount: 8, usage: 3 },
  { id: 2, domain: 'EMC', name: 'EMC 传导域标准分解', path: '传导限值 → 滤波器性能 → 电容/电感规格', relationCount: 6, usage: 2 },
  { id: 3, domain: 'EMC', name: 'ESD 防护标准分解', path: 'ESD等级 → 防护器件响应 → TVS管规格', relationCount: 4, usage: 1 },
  { id: 4, domain: '电池', name: '碳足迹追溯链', path: '碳足迹上限 → 正极材料碳排放 → 供应商碳报告', relationCount: 5, usage: 1 },
  { id: 5, domain: '电池', name: '材料溯源链', path: '溯源要求 → 产地证明 → OECD尽职调查', relationCount: 4, usage: 1 },
  { id: 6, domain: '软件', name: 'SBOM 合规链', path: 'SBOM覆盖率 → ECU固件清单 → 签名证书/许可证', relationCount: 5, usage: 2 },
]

export const newRelationships = [
  { id: 1, sourceNode: 'VDS-001 EMC辐射发射限值', targetNode: 'SDS-001 屏蔽效能', relType: '分解', method: '手动创建', creator: '张工', confidence: 100, version: 'V2.1', status: 'confirmed', handshakeId: 'HS-001' },
  { id: 2, sourceNode: 'VDS-001 EMC辐射发射限值', targetNode: 'SDS-003 线束布线间距', relType: '约束', method: '手动创建', creator: '张工', confidence: 100, version: 'V2.1', status: 'confirmed', handshakeId: 'HS-001' },
  { id: 3, sourceNode: 'VDS-002 EMC传导发射限值', targetNode: 'SDS-011 滤波器级联设计', relType: '分解', method: '模板引导', creator: '李工', confidence: 90, version: 'V2.1', status: 'confirmed', handshakeId: 'HS-002' },
  { id: 4, sourceNode: 'SDS-001 屏蔽效能', targetNode: 'SOR-001 导电密封条电阻', relType: '分解', method: '模板引导', creator: '李工', confidence: 90, version: 'V2.1', status: 'pending_handshake', handshakeId: null },
  { id: 5, sourceNode: 'VDS-006 碳足迹上限', targetNode: 'SDS-008 正极材料碳排放', relType: '分解', method: 'LLM 推荐', creator: 'AI 助手', confidence: 78, version: 'V2.2', status: 'pending_handshake', handshakeId: null },
  { id: 6, sourceNode: 'SDS-008 正极材料碳排放', targetNode: 'SOR-013 供应商碳报告', relType: '约束', method: 'LLM 推荐', creator: 'AI 助手', confidence: 85, version: 'V2.2', status: 'pending_handshake', handshakeId: null },
  { id: 7, sourceNode: 'VDS-007 钴含量溯源', targetNode: 'SDS-009 钴原矿产地证明', relType: '分解', method: '手动创建', creator: '孙工', confidence: 100, version: 'V2.2', status: 'rejected', handshakeId: 'HS-003' },
  { id: 8, sourceNode: 'VDS-003 ESD抗扰度', targetNode: 'SDS-005 ESD防护响应时间', relType: '影响', method: '模板引导', creator: '王工', confidence: 90, version: 'V2.0', status: 'confirmed', handshakeId: 'HS-001' },
]

// ==================== 握手会议数据 ====================
export const handshakeMeetings = [
  {
    id: 'HS-001', title: 'EMC 辐射域 VDS→SDS 分解关系确认', date: '2026-03-18', status: 'completed',
    participants: [
      { name: '张工', role: 'VDS Owner (EMC)', dept: '整车EMC组' },
      { name: '李工', role: 'SDS Owner (屏蔽)', dept: '零部件设计组' },
      { name: '王工', role: '域专家', dept: '电磁兼容实验室' },
    ],
    agenda: [
      { relId: 1, content: 'VDS-001 → SDS-001 屏蔽效能', result: 'agree', note: '' },
      { relId: 2, content: 'VDS-001 → SDS-003 线束布线间距', result: 'agree', note: '' },
      { relId: 8, content: 'VDS-003 → SDS-005 ESD防护响应时间', result: 'agree', note: '' },
    ],
    decision: '3条关系全部确认通过，纳入V2.1正式版本。',
    docUrl: '#plm-doc-hs001',
  },
  {
    id: 'HS-002', title: 'EMC 传导域关系确认 + 碳足迹初审', date: '2026-04-02', status: 'completed',
    participants: [
      { name: '李工', role: 'SDS Owner', dept: '零部件设计组' },
      { name: '赵工', role: 'SOR Owner', dept: '供应商质量组' },
      { name: '钱工', role: '碳足迹专家', dept: '可持续发展部' },
    ],
    agenda: [
      { relId: 3, content: 'VDS-002 → SDS-011 滤波器级联设计', result: 'agree', note: '' },
      { relId: 5, content: 'VDS-006 → SDS-008 正极材料碳排放 (LLM推荐)', result: 'pending', note: '需补充碳足迹计算边界说明' },
    ],
    decision: '传导域1条确认。碳足迹LLM推荐关系挂起，待钱工补充边界后二次评审。',
    docUrl: '#plm-doc-hs002',
  },
  {
    id: 'HS-003', title: '材料溯源域关系评审', date: '2026-04-15', status: 'completed',
    participants: [
      { name: '孙工', role: 'VDS Owner (电池)', dept: '电池系统组' },
      { name: '周工', role: 'SDS Owner', dept: '材料工程组' },
      { name: '吴工', role: '合规专家', dept: '法规合规部' },
    ],
    agenda: [
      { relId: 7, content: 'VDS-007 → SDS-009 钴原矿产地证明', result: 'reject', note: '关系粒度不足：应拆分为钴/锂/镍三条独立溯源链路，不能笼统映射' },
    ],
    decision: '1条关系驳回，需孙工拆分后重新提交握手。',
    docUrl: '#plm-doc-hs003',
  },
  {
    id: 'HS-004', title: '碳足迹 + SBOM 域待确认关系', date: '2026-04-22', status: 'scheduled',
    participants: [
      { name: '钱工', role: '碳足迹专家', dept: '可持续发展部' },
      { name: '赵工', role: '软件合规', dept: '智能驾驶部' },
      { name: '吴工', role: '合规专家', dept: '法规合规部' },
    ],
    agenda: [
      { relId: 5, content: 'VDS-006 → SDS-008 正极材料碳排放 (二次评审)', result: null, note: '' },
      { relId: 6, content: 'SDS-008 → SOR-013 供应商碳报告', result: null, note: '' },
      { relId: 4, content: 'SDS-001 → SOR-001 导电密封条电阻', result: null, note: '' },
    ],
    decision: null,
    docUrl: null,
  },
]

// ==================== 版本管理数据 ====================
export const versionHistory = [
  {
    version: 'V2.2', date: '2026-04-15', author: '孙工', status: 'draft',
    summary: '新增碳足迹和材料溯源域关系（LLM 推荐 + 手动）',
    changes: [
      { type: 'add', content: 'VDS-006 → SDS-008 正极材料碳排放', status: '待握手' },
      { type: 'add', content: 'SDS-008 → SOR-013 供应商碳报告', status: '待握手' },
      { type: 'add', content: 'VDS-007 → SDS-009 钴原矿产地证明', status: '已驳回' },
    ],
  },
  {
    version: 'V2.1', date: '2026-04-02', author: '张工', status: 'released',
    summary: 'EMC 辐射/传导域关系正式发布，经 HS-001、HS-002 握手确认',
    changes: [
      { type: 'add', content: 'VDS-001 → SDS-001 屏蔽效能', status: '已确认' },
      { type: 'add', content: 'VDS-001 → SDS-003 线束布线间距', status: '已确认' },
      { type: 'add', content: 'VDS-002 → SDS-011 滤波器级联设计', status: '已确认' },
      { type: 'add', content: 'VDS-003 → SDS-005 ESD防护响应时间', status: '已确认' },
    ],
  },
  {
    version: 'V2.0', date: '2026-03-15', author: '张工', status: 'released',
    summary: '从 Excel/PLM 完成首批关系集成',
    changes: [
      { type: 'import', content: '从 PLM BOM 导入 48 条关系', status: '已确认' },
      { type: 'import', content: '从工程师 Excel 导入 32 条关系', status: '已确认' },
    ],
  },
  {
    version: 'V1.0', date: '2026-02-20', author: '系统', status: 'released',
    summary: '初始版本：建立 EMC 域基础本体模型',
    changes: [
      { type: 'init', content: '创建 EMC 域概念模型（VDS/SDS/SOR 三层结构）', status: '已确认' },
      { type: 'init', content: '定义 4 种关系类型：分解/约束/影响/等价', status: '已确认' },
    ],
  },
]

export const versionBranches = [
  { name: 'main', desc: '主线版本（SU7 Ultra 量产车型）', head: 'V2.1', status: 'active' },
  { name: 'feature/compliance-ext', desc: '合规扩展分支（碳足迹+材料溯源）', head: 'V2.2', status: 'active', base: 'V2.1' },
  { name: 'feature/next-gen', desc: '下一代车型预研分支', head: 'V2.1-exp', status: 'active', base: 'V2.1' },
]
