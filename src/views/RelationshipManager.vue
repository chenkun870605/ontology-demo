<template>
  <div class="relationship-manager">
    <el-tabs v-model="activeTab" type="border-card">
      <!-- Tab 1: 关系集成 -->
      <el-tab-pane name="integration" label="关系集成">
        <div class="tab-desc">
          <el-alert type="info" :closable="false" show-icon>
            <template #title>现有关系散落在 PLM、Excel、MES、变更单等多个来源中，先把它们收拢到一张关系网上。</template>
          </el-alert>
        </div>

        <el-row :gutter="16" class="stats-row">
          <el-col :span="6" v-for="stat in integrationStats" :key="stat.label">
            <el-card shadow="hover" class="stat-card">
              <div class="stat-value">{{ stat.value }}</div>
              <div class="stat-label">{{ stat.label }}</div>
            </el-card>
          </el-col>
        </el-row>

        <el-card shadow="hover">
          <template #header>
            <div class="table-header">
              <span class="section-title">数据源集成进度</span>
              <el-button type="primary" size="small" @click="handleImport">新增数据源</el-button>
            </div>
          </template>
          <el-table :data="integrationSources" stripe>
            <el-table-column prop="source" label="关系来源" min-width="200" />
            <el-table-column prop="type" label="集成方式" width="120">
              <template #default="{ row }">
                <el-tag size="small" :type="row.type === 'API 对接' ? '' : row.type === '模板导入' ? 'success' : row.type === '适配器对接' ? 'warning' : 'info'">{{ row.type }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="format" label="数据格式" width="200" />
            <el-table-column prop="count" label="关系数" width="80" align="center" />
            <el-table-column prop="status" label="状态" width="100">
              <template #default="{ row }">
                <el-tag size="small" :type="row.status === 'done' ? 'success' : row.status === 'importing' ? 'warning' : 'info'" effect="dark">
                  {{ row.status === 'done' ? '已完成' : row.status === 'importing' ? '导入中' : '待启动' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="time" label="完成时间" width="120" />
          </el-table>
        </el-card>
      </el-tab-pane>

      <!-- Tab 2: 关系新建 -->
      <el-tab-pane name="creation" label="关系新建">
        <div class="tab-desc">
          <el-alert type="info" :closable="false" show-icon>
            <template #title>集成只能覆盖已有关系，大量跨系统映射需要手动创建、模板引导或 LLM 辅助推荐来新建。</template>
          </el-alert>
        </div>

        <!-- 模板库 -->
        <el-card shadow="hover" class="template-card">
          <template #header><span class="section-title">关系模板库</span></template>
          <el-row :gutter="12">
            <el-col :span="8" v-for="tpl in relationshipTemplates" :key="tpl.id">
              <el-card shadow="hover" class="tpl-item" @click="handleApplyTemplate(tpl)">
                <div class="tpl-header">
                  <el-tag size="small">{{ tpl.domain }}</el-tag>
                  <span class="tpl-usage">已用 {{ tpl.usage }} 次</span>
                </div>
                <div class="tpl-name">{{ tpl.name }}</div>
                <div class="tpl-path">{{ tpl.path }}</div>
                <div class="tpl-count">包含 {{ tpl.relationCount }} 条关系</div>
              </el-card>
            </el-col>
          </el-row>
        </el-card>

        <!-- 已创建的关系清单 -->
        <el-card shadow="hover">
          <template #header>
            <div class="table-header">
              <span class="section-title">已创建关系清单</span>
              <div>
                <el-button type="primary" size="small" @click="handleNewRelation">手动新建</el-button>
                <el-button type="success" size="small" @click="handleLLMRecommend">LLM 推荐</el-button>
              </div>
            </div>
          </template>
          <el-table :data="newRelationships" stripe>
            <el-table-column prop="sourceNode" label="源节点" min-width="200" />
            <el-table-column label="" width="40" align="center">
              <template #default>→</template>
            </el-table-column>
            <el-table-column prop="targetNode" label="目标节点" min-width="200" />
            <el-table-column prop="relType" label="关系类型" width="80">
              <template #default="{ row }">
                <el-tag size="small" :type="relTypeTag(row.relType)">{{ row.relType }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="method" label="创建方式" width="100">
              <template #default="{ row }">
                <el-tag size="small" effect="plain" :type="row.method === '手动创建' ? '' : row.method === '模板引导' ? 'success' : 'warning'">{{ row.method }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="confidence" label="置信度" width="90" align="center">
              <template #default="{ row }">
                <el-progress :percentage="row.confidence" :stroke-width="6" :color="row.confidence >= 90 ? '#67c23a' : '#e6a23c'" :show-text="true" style="width: 70px" />
              </template>
            </el-table-column>
            <el-table-column prop="version" label="版本" width="70" />
            <el-table-column prop="status" label="握手状态" width="100">
              <template #default="{ row }">
                <el-tag size="small" :type="handshakeStatusType(row.status)" effect="dark">{{ handshakeStatusLabel(row.status) }}</el-tag>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-tab-pane>

      <!-- Tab 3: 数据握手 -->
      <el-tab-pane name="handshake" label="数据握手">
        <div class="tab-desc">
          <el-alert type="info" :closable="false" show-icon>
            <template #title>握手 = 承接确认会议 + 决策文件。关系建好不等于业务认了，必须经各方逐条确认后才正式生效。</template>
          </el-alert>
        </div>

        <!-- 握手会议列表 -->
        <div class="meeting-list">
          <el-card v-for="meeting in handshakeMeetings" :key="meeting.id" shadow="hover" class="meeting-card">
            <template #header>
              <div class="meeting-header">
                <div class="meeting-title-row">
                  <el-tag :type="meeting.status === 'completed' ? 'success' : 'warning'" effect="dark" size="small">
                    {{ meeting.status === 'completed' ? '已完成' : '已排期' }}
                  </el-tag>
                  <span class="meeting-id">{{ meeting.id }}</span>
                  <span class="meeting-title">{{ meeting.title }}</span>
                </div>
                <span class="meeting-date">{{ meeting.date }}</span>
              </div>
            </template>

            <!-- 参与人 -->
            <div class="meeting-section">
              <div class="meeting-label">参与方</div>
              <div class="participant-list">
                <el-tag v-for="p in meeting.participants" :key="p.name" size="small" effect="plain" class="participant-tag">
                  {{ p.name }} · {{ p.role }}
                </el-tag>
              </div>
            </div>

            <!-- 议程 -->
            <div class="meeting-section">
              <div class="meeting-label">确认议程</div>
              <el-table :data="meeting.agenda" size="small" stripe>
                <el-table-column prop="content" label="关系" min-width="300" />
                <el-table-column prop="result" label="结果" width="100">
                  <template #default="{ row }">
                    <el-tag v-if="row.result === 'agree'" type="success" size="small" effect="dark">确认</el-tag>
                    <el-tag v-else-if="row.result === 'reject'" type="danger" size="small" effect="dark">驳回</el-tag>
                    <el-tag v-else-if="row.result === 'pending'" type="warning" size="small" effect="dark">挂起</el-tag>
                    <el-tag v-else type="info" size="small">待评审</el-tag>
                  </template>
                </el-table-column>
                <el-table-column prop="note" label="备注" min-width="250">
                  <template #default="{ row }">
                    <span class="note-text">{{ row.note || '-' }}</span>
                  </template>
                </el-table-column>
              </el-table>
            </div>

            <!-- 决策 -->
            <div class="meeting-section" v-if="meeting.decision">
              <div class="meeting-label">会议决议</div>
              <div class="decision-text">{{ meeting.decision }}</div>
            </div>

            <!-- 决策文件 -->
            <div class="meeting-footer" v-if="meeting.docUrl">
              <el-button type="primary" size="small" text @click="handleViewDoc(meeting)">
                查看决策文件
              </el-button>
            </div>
          </el-card>
        </div>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { integrationSources, relationshipTemplates, newRelationships, handshakeMeetings } from '../mock/data.js'

const activeTab = ref('integration')

const integrationStats = computed(() => {
  const total = integrationSources.reduce((sum, s) => sum + s.count, 0)
  const done = integrationSources.filter(s => s.status === 'done').reduce((sum, s) => sum + s.count, 0)
  return [
    { label: '数据源总数', value: integrationSources.length },
    { label: '已集成关系', value: done },
    { label: '导入中', value: integrationSources.filter(s => s.status === 'importing').length },
    { label: '集成完成率', value: Math.round(done / total * 100) + '%' },
  ]
})

function relTypeTag(type) {
  const map = { '分解': '', '约束': 'warning', '影响': 'danger', '等价': 'success' }
  return map[type] || 'info'
}

function handshakeStatusType(status) {
  if (status === 'confirmed') return 'success'
  if (status === 'pending_handshake') return 'warning'
  if (status === 'rejected') return 'danger'
  return 'info'
}

function handshakeStatusLabel(status) {
  if (status === 'confirmed') return '已确认'
  if (status === 'pending_handshake') return '待握手'
  if (status === 'rejected') return '已驳回'
  return status
}

function handleImport() { ElMessage.info('演示：打开数据源导入向导') }
function handleApplyTemplate(tpl) { ElMessage.success(`演示：应用模板「${tpl.name}」，预填 ${tpl.relationCount} 条关系`) }
function handleNewRelation() { ElMessage.info('演示：打开手动创建关系对话框（选择源/目标节点 + 关系类型）') }
function handleLLMRecommend() { ElMessage.success('演示：LLM 正在分析现有关系网，识别潜在映射...（术语语义匹配 + 结构模式推理 + 变更共现分析）') }
function handleViewDoc(meeting) { ElMessage.info(`演示：跳转到决策文件 ${meeting.id}（PLM 文档管理系统）`) }
</script>

<style scoped>
.relationship-manager { min-height: 100%; }
.tab-desc { margin-bottom: 16px; }
.section-title { font-size: 14px; font-weight: 600; color: #303133; }
.table-header { display: flex; justify-content: space-between; align-items: center; }

.stats-row { margin-bottom: 16px; }
.stat-card { text-align: center; }
.stat-value { font-size: 28px; font-weight: 700; color: #409eff; }
.stat-label { font-size: 12px; color: #909399; margin-top: 4px; }

.template-card { margin-bottom: 16px; }
.tpl-item { cursor: pointer; transition: all 0.2s; height: 100%; }
.tpl-item:hover { border-color: #409eff; }
.tpl-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }
.tpl-usage { font-size: 11px; color: #909399; }
.tpl-name { font-size: 14px; font-weight: 600; color: #303133; margin-bottom: 6px; }
.tpl-path { font-size: 12px; color: #606266; line-height: 1.5; margin-bottom: 6px; }
.tpl-count { font-size: 11px; color: #909399; }

.meeting-list { display: flex; flex-direction: column; gap: 16px; }
.meeting-card { }
.meeting-header { display: flex; justify-content: space-between; align-items: center; }
.meeting-title-row { display: flex; align-items: center; gap: 8px; }
.meeting-id { font-size: 12px; color: #909399; font-family: monospace; }
.meeting-title { font-size: 14px; font-weight: 600; color: #303133; }
.meeting-date { font-size: 13px; color: #606266; }
.meeting-section { margin-bottom: 16px; }
.meeting-label { font-size: 12px; color: #909399; font-weight: 600; margin-bottom: 8px; text-transform: uppercase; letter-spacing: 1px; }
.participant-list { display: flex; flex-wrap: wrap; gap: 8px; }
.participant-tag { font-size: 12px; }
.decision-text { font-size: 13px; color: #303133; line-height: 1.6; padding: 10px 12px; background: #f5f7fa; border-radius: 6px; border-left: 3px solid #409eff; }
.meeting-footer { text-align: right; border-top: 1px solid #ebeef5; padding-top: 12px; }
.note-text { font-size: 12px; color: #606266; }
</style>
