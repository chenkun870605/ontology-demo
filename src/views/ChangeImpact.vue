<template>
  <div class="change-impact">
    <!-- 变更输入区 -->
    <el-card shadow="hover" class="input-card">
      <template #header><span class="card-title">变更影响分析</span></template>
      <el-form :inline="true" size="default">
        <el-form-item label="变更源">
          <el-select v-model="selectedSource" placeholder="选择 VDS 参数" style="width: 260px" @change="handleSourceChange">
            <el-option v-for="key in Object.keys(impactAnalysis)" :key="key" :label="impactAnalysis[key].source.name" :value="key" />
          </el-select>
        </el-form-item>
        <el-form-item label="变更内容">
          <el-input v-model="changeContent" readonly placeholder="选择变更源后自动填充" style="width: 340px" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :disabled="!selectedSource" @click="analyze">
            分析影响
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 影响级联可视化 -->
    <el-card v-if="analyzed" shadow="hover" class="graph-card">
      <template #header>
        <div class="graph-header">
          <span class="card-title">影响级联图</span>
          <div class="legend">
            <span class="legend-item"><span class="dot high"></span>直接影响(高)</span>
            <span class="legend-item"><span class="dot medium"></span>间接影响(中)</span>
            <span class="legend-item"><span class="dot low"></span>复核(低)</span>
          </div>
        </div>
      </template>
      <ImpactGraph :data="currentImpact" :height="420" />
    </el-card>

    <!-- 空状态 -->
    <el-card v-if="!analyzed" shadow="hover" class="empty-card">
      <el-empty description="选择变更源并点击「分析影响」查看级联影响图">
        <template #image>
          <div style="font-size: 60px; line-height: 1">🔍</div>
        </template>
      </el-empty>
    </el-card>

    <!-- 影响清单表格 -->
    <el-card v-if="analyzed" shadow="hover" class="table-card">
      <template #header>
        <div class="table-header">
          <span class="card-title">影响清单</span>
          <el-button size="small" type="primary" plain @click="handleExport">导出清单</el-button>
        </div>
      </template>
      <el-table :data="flatImpactList" stripe>
        <el-table-column prop="target" label="影响对象" min-width="180" />
        <el-table-column prop="targetId" label="编号" width="100" />
        <el-table-column prop="level" label="层级" width="80">
          <template #default="{ row }">
            <el-tag :type="row.level === 'SDS' ? '' : 'success'" size="small">{{ row.level }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="type" label="影响类型" width="120" />
        <el-table-column prop="severity" label="影响程度" width="100">
          <template #default="{ row }">
            <el-tag :type="severityType(row.severity)" size="small" effect="dark">{{ severityLabel(row.severity) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="owner" label="负责人" width="100" />
        <el-table-column prop="status" label="状态" width="120">
          <template #default="{ row }">
            <el-tag :type="impactStatusType(row.status)" size="small">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'
import ImpactGraph from '../components/ImpactGraph.vue'
import { impactAnalysis } from '../mock/data.js'

const selectedSource = ref('')
const changeContent = ref('')
const analyzed = ref(false)
const currentImpact = ref({})

function handleSourceChange(val) {
  if (val && impactAnalysis[val]) {
    changeContent.value = impactAnalysis[val].source.change
    analyzed.value = false
  }
}

function analyze() {
  if (selectedSource.value) {
    currentImpact.value = impactAnalysis[selectedSource.value]
    analyzed.value = true
  }
}

const flatImpactList = computed(() => {
  if (!currentImpact.value.impacts) return []
  const list = []
  for (const sds of currentImpact.value.impacts) {
    list.push({ target: sds.target, targetId: sds.targetId, level: sds.level, type: sds.type, severity: sds.severity, owner: sds.owner, status: sds.status })
    for (const sor of (sds.children || [])) {
      list.push({ target: '  └ ' + sor.target, targetId: sor.targetId, level: sor.level, type: sor.type, severity: sor.severity, owner: sor.owner, status: sor.status })
    }
  }
  return list
})

function severityType(s) {
  if (s === 'high') return 'danger'
  if (s === 'medium') return 'warning'
  return 'info'
}

function severityLabel(s) {
  if (s === 'high') return '高'
  if (s === 'medium') return '中'
  return '低'
}

function impactStatusType(s) {
  if (s === '已确认' || s === '已调整' || s === '无需变更') return 'success'
  if (s === '待确认' || s === '评审中' || s === '评估中') return 'warning'
  if (s === '缺失') return 'danger'
  return ''
}

function handleExport() {
  ElMessage.success('导出功能演示：影响清单已导出为 Excel')
}
</script>

<style scoped>
.change-impact { display: flex; flex-direction: column; gap: 16px; }
.card-title { font-size: 15px; font-weight: 600; color: #303133; }
.graph-header { display: flex; justify-content: space-between; align-items: center; }
.legend { display: flex; gap: 16px; }
.legend-item { display: flex; align-items: center; gap: 4px; font-size: 12px; color: #606266; }
.dot { width: 10px; height: 10px; border-radius: 50%; display: inline-block; }
.dot.high { background: #f56c6c; }
.dot.medium { background: #e6a23c; }
.dot.low { background: #909399; }
.table-header { display: flex; justify-content: space-between; align-items: center; }
.empty-card { min-height: 300px; display: flex; align-items: center; justify-content: center; }
</style>
