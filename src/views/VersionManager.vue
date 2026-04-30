<template>
  <div class="version-manager">
    <!-- 分支概览 -->
    <el-card shadow="hover" class="branch-card">
      <template #header><span class="section-title">分支管理</span></template>
      <el-row :gutter="12">
        <el-col :span="8" v-for="branch in versionBranches" :key="branch.name">
          <el-card shadow="hover" :class="['branch-item', { 'is-main': branch.name === 'main' }]">
            <div class="branch-header">
              <el-tag :type="branch.name === 'main' ? 'danger' : ''" size="small" effect="dark">{{ branch.name }}</el-tag>
              <el-tag type="success" size="small" effect="plain">{{ branch.status }}</el-tag>
            </div>
            <div class="branch-desc">{{ branch.desc }}</div>
            <div class="branch-meta">
              <span>HEAD: <strong>{{ branch.head }}</strong></span>
              <span v-if="branch.base"> | 基于: {{ branch.base }}</span>
            </div>
            <div class="branch-actions" v-if="branch.name !== 'main'">
              <el-button size="small" type="primary" text @click="handleMerge(branch)">合并到 main</el-button>
              <el-button size="small" type="default" text @click="handleDiff(branch)">对比差异</el-button>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </el-card>

    <!-- 版本时间线 -->
    <el-card shadow="hover">
      <template #header>
        <div class="table-header">
          <span class="section-title">版本历史</span>
          <el-button type="primary" size="small" @click="handleSnapshot">创建快照</el-button>
        </div>
      </template>

      <el-timeline>
        <el-timeline-item
          v-for="ver in versionHistory"
          :key="ver.version"
          :timestamp="ver.date"
          placement="top"
          :type="ver.status === 'released' ? 'success' : 'warning'"
          :hollow="ver.status !== 'released'"
          size="large"
        >
          <el-card shadow="hover" class="version-card">
            <div class="ver-header">
              <div class="ver-title">
                <span class="ver-name">{{ ver.version }}</span>
                <el-tag :type="ver.status === 'released' ? 'success' : 'warning'" size="small" effect="dark">
                  {{ ver.status === 'released' ? '已发布' : '草稿' }}
                </el-tag>
                <span class="ver-author">{{ ver.author }}</span>
              </div>
              <div class="ver-actions">
                <el-button size="small" text type="primary" @click="handleViewVersion(ver)">查看详情</el-button>
                <el-button v-if="ver.status === 'released'" size="small" text @click="handleCompare(ver)">对比</el-button>
                <el-button v-if="ver.status === 'draft'" size="small" text type="success" @click="handleRelease(ver)">发布</el-button>
              </div>
            </div>
            <div class="ver-summary">{{ ver.summary }}</div>

            <el-table :data="ver.changes" size="small" class="change-table">
              <el-table-column label="变更类型" width="90">
                <template #default="{ row }">
                  <el-tag :type="changeTypeTag(row.type)" size="small">{{ changeTypeLabel(row.type) }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="content" label="变更内容" min-width="350" />
              <el-table-column prop="status" label="状态" width="90">
                <template #default="{ row }">
                  <el-tag :type="row.status === '已确认' ? 'success' : row.status === '已驳回' ? 'danger' : 'warning'" size="small" effect="plain">
                    {{ row.status }}
                  </el-tag>
                </template>
              </el-table-column>
            </el-table>
          </el-card>
        </el-timeline-item>
      </el-timeline>
    </el-card>

    <!-- 版本对比弹窗 -->
    <el-dialog v-model="showDiff" title="版本对比" width="700px">
      <div class="diff-header">
        <el-tag type="info">V2.0</el-tag>
        <span class="diff-arrow">→</span>
        <el-tag type="success">V2.1</el-tag>
      </div>
      <el-table :data="diffData" size="small" stripe>
        <el-table-column label="变更" width="70">
          <template #default="{ row }">
            <el-tag :type="row.op === '+' ? 'success' : row.op === '-' ? 'danger' : 'warning'" size="small" effect="dark">{{ row.op }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="relation" label="关系" min-width="300" />
        <el-table-column prop="detail" label="说明" min-width="200" />
      </el-table>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { versionHistory, versionBranches } from '../mock/data.js'

const showDiff = ref(false)

const diffData = [
  { op: '+', relation: 'VDS-001 → SDS-001 屏蔽效能', detail: '新增分解关系，HS-001 确认' },
  { op: '+', relation: 'VDS-001 → SDS-003 线束布线间距', detail: '新增约束关系，HS-001 确认' },
  { op: '+', relation: 'VDS-002 → SDS-011 滤波器级联设计', detail: '新增分解关系，HS-002 确认' },
  { op: '+', relation: 'VDS-003 → SDS-005 ESD防护响应时间', detail: '新增影响关系，HS-001 确认' },
]

function changeTypeTag(type) {
  const map = { add: 'success', import: '', init: 'info', modify: 'warning', delete: 'danger' }
  return map[type] || 'info'
}

function changeTypeLabel(type) {
  const map = { add: '新增', import: '导入', init: '初始化', modify: '修改', delete: '删除' }
  return map[type] || type
}

function handleMerge(branch) { ElMessage.success(`演示：将分支 ${branch.name} 合并到 main（需通过握手确认流程）`) }
function handleDiff(branch) { showDiff.value = true }
function handleSnapshot() { ElMessage.info('演示：创建当前关系网全量快照 V2.3-snapshot') }
function handleViewVersion(ver) { ElMessage.info(`演示：查看 ${ver.version} 关系网完整视图`) }
function handleCompare(ver) { showDiff.value = true }
function handleRelease(ver) { ElMessage.success(`演示：${ver.version} 需先完成所有待握手关系的确认，才能发布为正式版本`) }
</script>

<style scoped>
.version-manager { display: flex; flex-direction: column; gap: 16px; }
.section-title { font-size: 14px; font-weight: 600; color: #303133; }
.table-header { display: flex; justify-content: space-between; align-items: center; }

.branch-card { }
.branch-item { height: 100%; transition: all 0.2s; }
.branch-item.is-main { border-left: 3px solid #f56c6c; }
.branch-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }
.branch-desc { font-size: 13px; color: #606266; margin-bottom: 8px; }
.branch-meta { font-size: 12px; color: #909399; margin-bottom: 8px; }
.branch-meta strong { color: #303133; }
.branch-actions { border-top: 1px solid #ebeef5; padding-top: 8px; }

.version-card { }
.ver-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }
.ver-title { display: flex; align-items: center; gap: 8px; }
.ver-name { font-size: 16px; font-weight: 700; color: #303133; font-family: monospace; }
.ver-author { font-size: 12px; color: #909399; }
.ver-summary { font-size: 13px; color: #606266; margin-bottom: 12px; line-height: 1.5; }
.change-table { margin-top: 8px; }

.diff-header { display: flex; align-items: center; gap: 12px; justify-content: center; margin-bottom: 16px; }
.diff-arrow { font-size: 18px; color: #909399; }
</style>
