<template>
  <div class="attribute-mapping">
    <el-row :gutter="16">
      <!-- 筛选面板 -->
      <el-col :span="6">
        <el-card shadow="hover" class="filter-card">
          <template #header><span class="card-title">筛选条件</span></template>
          <el-form label-position="top" size="default">
            <el-form-item label="追溯维度">
              <el-select v-model="filters.dimension" clearable placeholder="全部维度" style="width: 100%">
                <el-option v-for="d in dimensions" :key="d" :label="d" :value="d" />
              </el-select>
            </el-form-item>
            <el-form-item label="业务域">
              <el-select v-model="filters.domain" clearable placeholder="全部业务域" style="width: 100%">
                <el-option v-for="d in domains" :key="d" :label="d" :value="d" />
              </el-select>
            </el-form-item>
            <el-form-item label="映射状态">
              <el-select v-model="filters.status" clearable placeholder="全部状态" style="width: 100%">
                <el-option label="已确认" value="confirmed" />
                <el-option label="待确认" value="pending" />
                <el-option label="缺失" value="missing" />
              </el-select>
            </el-form-item>
            <el-form-item label="关键词搜索">
              <el-input v-model="filters.keyword" clearable placeholder="搜索 VDS/SDS/SOR..." />
            </el-form-item>
          </el-form>
          <div class="filter-stats">
            <el-statistic title="匹配记录数" :value="filteredData.length" />
          </div>
        </el-card>
      </el-col>

      <!-- 主表格 -->
      <el-col :span="18">
        <el-card shadow="hover">
          <template #header>
            <div class="table-header">
              <span class="card-title">VDS → SDS → SOR 属性映射表</span>
              <el-tag size="small">共 {{ filteredData.length }} 条映射</el-tag>
            </div>
          </template>
          <el-table :data="filteredData" stripe row-key="id" :expand-row-keys="expandedRows" @expand-change="handleExpand">
            <el-table-column type="expand">
              <template #default="{ row }">
                <div class="expand-content">
                  <div class="expand-item">
                    <strong>映射约束：</strong>{{ row.constraint }}
                  </div>
                  <div class="expand-item">
                    <strong>变更历史：</strong>{{ row.history }}
                  </div>
                  <div class="expand-item">
                    <strong>映射链路：</strong>
                    <el-steps :active="3" simple style="margin-top: 8px">
                      <el-step :title="row.vdsId" :description="row.vds" />
                      <el-step :title="row.sdsId" :description="row.sds" />
                      <el-step :title="row.sorId" :description="row.sor" />
                    </el-steps>
                  </div>
                </div>
              </template>
            </el-table-column>
            <el-table-column prop="vds" label="VDS 参数" min-width="160" />
            <el-table-column prop="sds" label="SDS 指标" min-width="150" />
            <el-table-column prop="sor" label="SOR 规格" min-width="200" />
            <el-table-column prop="dimension" label="追溯维度" width="100">
              <template #default="{ row }">
                <el-tag :type="dimensionTagType(row.dimension)" size="small">{{ row.dimension }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="status" label="映射状态" width="100">
              <template #default="{ row }">
                <el-tag :type="statusTagType(row.status)" size="small" effect="dark">{{ statusLabel(row.status) }}</el-tag>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { mappingData } from '../mock/data.js'

const filters = ref({ dimension: '', domain: '', status: '', keyword: '' })
const expandedRows = ref([])

const dimensions = ['工程属性', '碳足迹', '材料溯源', 'SBOM', '再生含量', '危险物质']
const domains = ['EMC', '电池', '软件', '热管理', '结构']

const filteredData = computed(() => {
  return mappingData.filter(row => {
    if (filters.value.dimension && row.dimension !== filters.value.dimension) return false
    if (filters.value.status && row.status !== filters.value.status) return false
    if (filters.value.keyword) {
      const kw = filters.value.keyword.toLowerCase()
      if (!row.vds.toLowerCase().includes(kw) && !row.sds.toLowerCase().includes(kw) && !row.sor.toLowerCase().includes(kw)) return false
    }
    return true
  })
})

function handleExpand(row, expanded) {
  expandedRows.value = expanded ? [row.id] : []
}

function statusTagType(status) {
  if (status === 'confirmed') return 'success'
  if (status === 'pending') return 'warning'
  return 'danger'
}

function statusLabel(status) {
  if (status === 'confirmed') return '已确认'
  if (status === 'pending') return '待确认'
  return '缺失'
}

function dimensionTagType(dim) {
  const map = { '工程属性': '', '碳足迹': 'success', '材料溯源': 'warning', 'SBOM': 'danger' }
  return map[dim] || 'info'
}
</script>

<style scoped>
.attribute-mapping { min-height: 100%; }
.card-title { font-size: 15px; font-weight: 600; color: #303133; }
.table-header { display: flex; justify-content: space-between; align-items: center; }
.filter-card { position: sticky; top: 0; }
.filter-stats { margin-top: 16px; text-align: center; }
.expand-content { padding: 12px 20px; }
.expand-item { margin-bottom: 12px; line-height: 1.8; color: #606266; }
.expand-item strong { color: #303133; margin-right: 8px; }
</style>
