<template>
  <div class="compliance-tracker">
    <el-tabs v-model="activeTab" type="border-card">
      <el-tab-pane
        v-for="(data, key) in complianceData"
        :key="key"
        :name="key"
        :label="data.name.split('(')[0].trim()"
      >
        <!-- 顶部概览 -->
        <div class="overview-section">
          <el-row :gutter="16" align="middle">
            <el-col :span="8">
              <div class="priority-badge">
                <el-tag :type="priorityType(data.priority)" size="large" effect="dark">{{ data.priority }}</el-tag>
                <span class="reg-name">{{ data.name }}</span>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="countdown" v-if="data.deadline !== '持续合规'">
                <div class="countdown-label">距截止日</div>
                <div class="countdown-value" :class="{ urgent: daysUntil(data.deadline) < 365 }">
                  {{ daysUntil(data.deadline) }} 天
                </div>
                <div class="countdown-date">{{ data.deadline }}</div>
              </div>
              <div class="countdown" v-else>
                <div class="countdown-label">合规类型</div>
                <div class="countdown-value ongoing">持续合规</div>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="readiness">
                <div class="readiness-label">总体就绪率</div>
                <el-progress
                  type="dashboard"
                  :percentage="data.readiness"
                  :width="100"
                  :color="progressColor(data.readiness)"
                />
              </div>
            </el-col>
          </el-row>
        </div>

        <!-- 数据维度覆盖率 -->
        <el-card shadow="never" class="dimension-card">
          <template #header><span class="section-title">数据维度覆盖率</span></template>
          <el-table :data="data.dimensions" stripe size="default">
            <el-table-column prop="name" label="维度" min-width="200" />
            <el-table-column prop="progress" label="覆盖率" width="300">
              <template #default="{ row }">
                <div class="progress-cell">
                  <el-progress :percentage="row.progress" :color="progressColor(row.progress)" :stroke-width="12" />
                </div>
              </template>
            </el-table-column>
            <el-table-column prop="detail" label="数据链说明" min-width="300" />
          </el-table>
        </el-card>

        <!-- 数据链追溯（支持文档跳转） -->
        <el-card shadow="never" class="chain-card" v-if="data.dataChain && data.dataChain.length">
          <template #header>
            <div class="chain-header">
              <span class="section-title">数据链追溯（支持文档跳转）</span>
              <div class="chain-legend">
                <span class="legend-item"><span class="legend-dot plm"></span>PLM 文档</span>
                <span class="legend-item"><span class="legend-dot mes"></span>MES 报告</span>
                <span class="legend-item"><span class="legend-dot srm"></span>SRM 提交件</span>
              </div>
            </div>
          </template>
          <el-table :data="data.dataChain" stripe size="default">
            <el-table-column prop="vds" label="VDS 参数" min-width="180">
              <template #default="{ row }">
                <div class="chain-cell">
                  <span>{{ row.vds }}</span>
                  <el-button size="small" type="primary" text class="doc-link" @click="handleDocJump('PLM', row.vds)">
                    PLM
                  </el-button>
                </div>
              </template>
            </el-table-column>
            <el-table-column label="" width="40">
              <template #default>→</template>
            </el-table-column>
            <el-table-column prop="sds" label="SDS 指标" min-width="180">
              <template #default="{ row }">
                <div class="chain-cell">
                  <span>{{ row.sds }}</span>
                  <el-button size="small" type="success" text class="doc-link" @click="handleDocJump('MES', row.sds)">
                    MES
                  </el-button>
                </div>
              </template>
            </el-table-column>
            <el-table-column label="" width="40">
              <template #default>→</template>
            </el-table-column>
            <el-table-column prop="sor" label="SOR 规格" min-width="200">
              <template #default="{ row }">
                <div class="chain-cell">
                  <span>{{ row.sor }}</span>
                  <el-button size="small" type="warning" text class="doc-link" @click="handleDocJump('SRM', row.sor)">
                    SRM
                  </el-button>
                </div>
              </template>
            </el-table-column>
            <el-table-column prop="status" label="链路状态" width="100">
              <template #default="{ row }">
                <el-tag :type="chainStatusType(row.status)" size="small" effect="dark">{{ chainStatusLabel(row.status) }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="追溯" width="80" align="center">
              <template #default="{ row }">
                <el-button v-if="row.status === 'missing'" size="small" type="danger" text @click="handleAlert(row)">告警</el-button>
                <el-button v-else size="small" type="primary" text @click="handleTrace(row)">穿透</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { complianceData } from '../mock/data.js'

const activeTab = ref('batteryPassport')

function handleDocJump(system, item) {
  ElMessage.success(`演示：跳转到 ${system} 系统 →「${item}」源文档页面`)
}

function handleTrace(row) {
  ElMessage.info(`演示：正向穿透追溯 → ${row.vds} → ${row.sds} → ${row.sor} → 证据文件`)
}

function handleAlert(row) {
  ElMessage.warning(`告警：「${row.sor}」数据链缺失，需补充供应商提交件`)
}

function daysUntil(dateStr) {
  const target = new Date(dateStr)
  const now = new Date()
  return Math.max(0, Math.ceil((target - now) / (1000 * 60 * 60 * 24)))
}

function priorityType(p) {
  if (p === 'P0') return 'danger'
  if (p === 'P1') return 'warning'
  if (p === 'P2') return ''
  return 'info'
}

function progressColor(val) {
  if (val >= 80) return '#67c23a'
  if (val >= 60) return '#409eff'
  if (val >= 40) return '#e6a23c'
  return '#f56c6c'
}

function chainStatusType(s) {
  if (s === 'ok') return 'success'
  if (s === 'partial') return 'warning'
  return 'danger'
}

function chainStatusLabel(s) {
  if (s === 'ok') return '完整'
  if (s === 'partial') return '部分'
  return '缺失'
}
</script>

<style scoped>
.compliance-tracker { min-height: 100%; }
.overview-section { padding: 20px 0; border-bottom: 1px solid #ebeef5; margin-bottom: 16px; }
.priority-badge { display: flex; align-items: center; gap: 12px; }
.reg-name { font-size: 14px; color: #606266; font-weight: 500; }
.countdown { text-align: center; }
.countdown-label { font-size: 12px; color: #909399; margin-bottom: 4px; }
.countdown-value { font-size: 32px; font-weight: 700; color: #303133; }
.countdown-value.urgent { color: #f56c6c; }
.countdown-value.ongoing { font-size: 20px; color: #409eff; }
.countdown-date { font-size: 12px; color: #909399; margin-top: 4px; }
.readiness { display: flex; flex-direction: column; align-items: center; }
.readiness-label { font-size: 12px; color: #909399; margin-bottom: 8px; }
.section-title { font-size: 14px; font-weight: 600; color: #303133; }
.dimension-card { margin-bottom: 16px; }
.chain-card { margin-bottom: 16px; }
.chain-header { display: flex; justify-content: space-between; align-items: center; }
.chain-legend { display: flex; gap: 14px; }
.legend-item { display: flex; align-items: center; gap: 4px; font-size: 12px; color: #606266; }
.legend-dot { width: 8px; height: 8px; border-radius: 50%; display: inline-block; }
.legend-dot.plm { background: #409eff; }
.legend-dot.mes { background: #67c23a; }
.legend-dot.srm { background: #e6a23c; }
.chain-cell { display: flex; align-items: center; justify-content: space-between; }
.doc-link { padding: 2px 6px; font-size: 11px; }
.progress-cell { padding-right: 20px; }
</style>
