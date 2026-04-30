<template>
  <div class="dashboard">
    <el-row :gutter="16" class="kpi-row">
      <el-col :span="6">
        <el-card shadow="hover" class="kpi-card">
          <div class="kpi-label">对象实例总数</div>
          <div class="kpi-value">{{ stats.total_objects }}</div>
          <div class="kpi-sub">{{ Object.keys(stats.by_type || {}).length }} 种类型</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="kpi-card">
          <div class="kpi-label">关系总数</div>
          <div class="kpi-value">{{ stats.total_relations }}</div>
          <div class="kpi-sub">{{ stats.by_domain ? Object.keys(stats.by_domain).length : 0 }} 个领域</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="kpi-card">
          <div class="kpi-label">约束规则校验</div>
          <div class="kpi-value" :style="{color: validate.failed > 0 ? '#f56c6c' : '#67c23a'}">
            {{ validate.passed }}/{{ validate.total_rules }}
          </div>
          <div class="kpi-sub">{{ validate.failed }} 条违反</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="kpi-card">
          <div class="kpi-label">追溯链断点</div>
          <div class="kpi-value" :style="{color: gaps.errors > 0 ? '#f56c6c' : '#67c23a'}">
            {{ gaps.total_gaps }}
          </div>
          <div class="kpi-sub">{{ gaps.errors }} ERROR / {{ gaps.warnings }} WARNING</div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16">
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header><span class="card-title">对象分布（按类型）</span></template>
          <div ref="typeChartRef" style="height:300px"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header><span class="card-title">约束规则校验结果</span></template>
          <el-table :data="validate.results || []" size="small" stripe>
            <el-table-column prop="rule_id" label="规则" width="70" />
            <el-table-column prop="name" label="名称" show-overflow-tooltip />
            <el-table-column prop="severity" label="级别" width="80">
              <template #default="{ row }">
                <el-tag :type="row.severity==='ERROR'?'danger':'warning'" size="small">{{ row.severity }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="status" label="结果" width="70">
              <template #default="{ row }">
                <el-tag :type="row.status==='PASS'?'success':'danger'" size="small">{{ row.status }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="violation_count" label="违反数" width="70" />
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <el-card shadow="hover" style="margin-top:16px">
      <template #header><span class="card-title">追溯链断点详情</span></template>
      <el-table :data="gaps.gaps || []" size="small" stripe max-height="300">
        <el-table-column prop="rule" label="规则" width="70" />
        <el-table-column prop="severity" label="级别" width="80">
          <template #default="{ row }">
            <el-tag :type="row.severity==='ERROR'?'danger':'warning'" size="small">{{ row.severity }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="object_id" label="对象ID" width="100" />
        <el-table-column prop="object_name" label="对象名称" show-overflow-tooltip />
        <el-table-column prop="missing" label="缺失关系" />
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import { objects } from '../api/objects'
import { analysis } from '../api/analysis'

const stats = ref({ total_objects: 0, total_relations: 0, by_type: {}, by_domain: {} })
const validate = ref({ total_rules: 0, passed: 0, failed: 0, results: [] })
const gaps = ref({ total_gaps: 0, errors: 0, warnings: 0, gaps: [] })

const typeChartRef = ref(null)
let typeChart = null

async function loadData() {
  const [s, v, g] = await Promise.all([
    objects.stats(),
    analysis.validate(),
    analysis.gaps(),
  ])
  stats.value = s
  validate.value = v
  gaps.value = g

  await nextTick()
  renderTypeChart(s.by_type)
}

function renderTypeChart(byType) {
  if (!typeChartRef.value) return
  typeChart = echarts.init(typeChartRef.value)
  const data = Object.entries(byType || {}).map(([name, value]) => ({ name, value }))
  typeChart.setOption({
    tooltip: { trigger: 'item' },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      data,
      emphasis: { itemStyle: { shadowBlur: 10, shadowOffsetX: 0, shadowColor: 'rgba(0,0,0,0.5)' } },
      label: { formatter: '{b}: {c}' },
    }]
  })
}

function handleResize() { typeChart?.resize() }

onMounted(() => {
  loadData()
  window.addEventListener('resize', handleResize)
})
onUnmounted(() => {
  typeChart?.dispose()
  window.removeEventListener('resize', handleResize)
})
</script>

<style scoped>
.dashboard { display: flex; flex-direction: column; gap: 16px; }
.kpi-card { text-align: center; }
.kpi-label { font-size: 13px; color: #909399; }
.kpi-value { font-size: 32px; font-weight: 700; color: #303133; margin: 8px 0 4px; }
.kpi-sub { font-size: 12px; color: #909399; }
.card-title { font-size: 15px; font-weight: 600; color: #303133; }
</style>
