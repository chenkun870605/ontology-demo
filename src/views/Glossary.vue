<template>
  <div class="glossary">
    <el-card shadow="hover">
      <template #header>
        <div class="glossary-header">
          <span class="card-title">统一术语表</span>
          <div class="search-bar">
            <el-input v-model="keyword" clearable placeholder="搜索术语..." style="width: 240px" />
            <el-select v-model="domainFilter" clearable placeholder="按域筛选" style="width: 140px">
              <el-option label="全部" value="" />
              <el-option label="EMC 相关" value="EMC" />
              <el-option label="合规相关" value="compliance" />
              <el-option label="架构相关" value="architecture" />
            </el-select>
          </div>
        </div>
      </template>

      <el-table :data="filteredData" stripe row-key="id">
        <el-table-column type="expand">
          <template #default="{ row }">
            <div class="expand-content">
              <div class="expand-item">
                <strong>详细定义：</strong>{{ row.definition }}
              </div>
              <div class="expand-item" v-if="row.example">
                <strong>使用示例：</strong>{{ row.example }}
              </div>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="unified" label="统一术语" width="180">
          <template #default="{ row }">
            <span class="term-name">{{ row.unified }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="rdTerm" label="研发叫法" width="150">
          <template #default="{ row }">
            <el-tag size="small" type="primary" effect="plain">{{ row.rdTerm }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="prodTerm" label="生产叫法" width="150">
          <template #default="{ row }">
            <el-tag size="small" type="success" effect="plain">{{ row.prodTerm }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="scmTerm" label="供应链叫法" width="160">
          <template #default="{ row }">
            <el-tag size="small" type="warning" effect="plain">{{ row.scmTerm }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="definition" label="定义" min-width="280" show-overflow-tooltip />
        <el-table-column prop="relatedCount" label="关联属性数" width="100" align="center">
          <template #default="{ row }">
            <el-badge v-if="row.relatedCount > 0" :value="row.relatedCount" type="primary" />
            <span v-else class="no-relation">-</span>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { glossaryData } from '../mock/data.js'

const keyword = ref('')
const domainFilter = ref('')

const filteredData = computed(() => {
  return glossaryData.filter(row => {
    // 关键词搜索
    if (keyword.value) {
      const kw = keyword.value.toLowerCase()
      const searchFields = [row.unified, row.rdTerm, row.prodTerm, row.scmTerm, row.definition].join(' ').toLowerCase()
      if (!searchFields.includes(kw)) return false
    }
    // 域筛选
    if (domainFilter.value === 'EMC') {
      return ['EMC 辐射发射', 'EMC 传导发射', 'ESD 静电放电', '屏蔽效能(SE)', '滤波器插入损耗(IL)'].includes(row.unified)
    }
    if (domainFilter.value === 'compliance') {
      return ['SBOM 软件物料清单', '碳足迹', '材料溯源', '电池护照', 'OTA 空中升级'].includes(row.unified)
    }
    if (domainFilter.value === 'architecture') {
      return ['VDS 整车设计规格', 'SDS 系统设计规格', 'SOR 供应商运营要求', '本体(Ontology)', '白痴指数'].includes(row.unified)
    }
    return true
  })
})
</script>

<style scoped>
.glossary { min-height: 100%; }
.glossary-header { display: flex; justify-content: space-between; align-items: center; }
.card-title { font-size: 15px; font-weight: 600; color: #303133; }
.search-bar { display: flex; gap: 12px; }
.term-name { font-weight: 600; color: #303133; }
.expand-content { padding: 12px 20px; }
.expand-item { margin-bottom: 10px; line-height: 1.8; color: #606266; }
.expand-item strong { color: #303133; margin-right: 8px; }
.no-relation { color: #c0c4cc; }
</style>
