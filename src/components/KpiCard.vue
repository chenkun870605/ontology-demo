<template>
  <el-card shadow="hover" class="kpi-card">
    <div class="kpi-header">
      <span class="kpi-label">{{ label }}</span>
      <el-tag v-if="tag" :type="tagType" size="small">{{ tag }}</el-tag>
    </div>
    <div class="kpi-value">
      <span class="main-value">{{ value }}</span>
      <span v-if="unit" class="unit">{{ unit }}</span>
    </div>
    <el-progress
      v-if="showProgress"
      :percentage="progressValue"
      :color="progressColor"
      :stroke-width="8"
      :show-text="false"
      style="margin-top: 12px"
    />
    <div v-if="baseline" class="kpi-baseline">
      基线: {{ baseline }}
    </div>
  </el-card>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  label: String,
  value: [String, Number],
  unit: String,
  tag: String,
  tagType: { type: String, default: '' },
  showProgress: { type: Boolean, default: false },
  progressValue: { type: Number, default: 0 },
  baseline: String,
})

const progressColor = computed(() => {
  if (props.progressValue >= 80) return '#67c23a'
  if (props.progressValue >= 60) return '#409eff'
  if (props.progressValue >= 40) return '#e6a23c'
  return '#f56c6c'
})
</script>

<style scoped>
.kpi-card {
  height: 100%;
}

.kpi-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.kpi-label {
  font-size: 13px;
  color: #909399;
  font-weight: 500;
}

.kpi-value {
  display: flex;
  align-items: baseline;
  gap: 4px;
}

.main-value {
  font-size: 28px;
  font-weight: 700;
  color: #303133;
}

.unit {
  font-size: 14px;
  color: #606266;
}

.kpi-baseline {
  font-size: 12px;
  color: #909399;
  margin-top: 8px;
}
</style>
