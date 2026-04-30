<template>
  <div>
    <el-tabs v-model="activeTab">
      <el-tab-pane label="对象类型" name="objectTypes">
        <div class="toolbar">
          <el-button type="primary" size="small" @click="openOTDialog()">新增对象类型</el-button>
        </div>
        <el-table :data="objectTypeList" stripe v-loading="loading">
          <el-table-column prop="id" label="ID" width="180" />
          <el-table-column prop="name_cn" label="中文名" width="140" />
          <el-table-column prop="description" label="描述" show-overflow-tooltip />
          <el-table-column prop="source_system" label="来源系统" width="120" />
          <el-table-column prop="instance_count" label="实例数" width="80" />
          <el-table-column label="字段数" width="80">
            <template #default="{ row }">{{ (row.fields || []).length }}</template>
          </el-table-column>
          <el-table-column label="操作" width="140">
            <template #default="{ row }">
              <el-button text size="small" @click="openOTDialog(row)">编辑</el-button>
              <el-popconfirm title="确认删除?" @confirm="deleteOT(row.id)">
                <template #reference>
                  <el-button text size="small" type="danger">删除</el-button>
                </template>
              </el-popconfirm>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>

      <el-tab-pane label="关系类型" name="relationTypes">
        <div class="toolbar">
          <el-button type="primary" size="small" @click="openRTDialog()">新增关系类型</el-button>
        </div>
        <el-table :data="relationTypeList" stripe v-loading="loading">
          <el-table-column prop="id" label="ID" width="140" />
          <el-table-column prop="name_cn" label="中文名" width="120" />
          <el-table-column prop="description" label="描述" show-overflow-tooltip />
          <el-table-column prop="cardinality" label="基数" width="80" />
          <el-table-column label="合法路径" width="120">
            <template #default="{ row }">{{ (row.valid_paths || []).length }} 条</template>
          </el-table-column>
          <el-table-column label="操作" width="140">
            <template #default="{ row }">
              <el-button text size="small" @click="openRTDialog(row)">编辑</el-button>
              <el-popconfirm title="确认删除?" @confirm="deleteRT(row.id)">
                <template #reference>
                  <el-button text size="small" type="danger">删除</el-button>
                </template>
              </el-popconfirm>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>

      <el-tab-pane label="约束规则" name="constraints">
        <div class="toolbar">
          <el-button type="primary" size="small" @click="openCDialog()">新增约束规则</el-button>
        </div>
        <el-table :data="constraintList" stripe v-loading="loading">
          <el-table-column prop="id" label="ID" width="80" />
          <el-table-column prop="category" label="类别" width="80">
            <template #default="{ row }">
              <el-tag size="small">{{ {C:'完整性',S:'结构',L:'生命周期'}[row.category] || row.category }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="severity" label="级别" width="90">
            <template #default="{ row }">
              <el-tag :type="row.severity==='ERROR'?'danger':'warning'" size="small">{{ row.severity }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="name" label="规则名称" />
          <el-table-column prop="description" label="描述" show-overflow-tooltip />
          <el-table-column label="操作" width="140">
            <template #default="{ row }">
              <el-button text size="small" @click="openCDialog(row)">编辑</el-button>
              <el-popconfirm title="确认删除?" @confirm="deleteC(row.id)">
                <template #reference>
                  <el-button text size="small" type="danger">删除</el-button>
                </template>
              </el-popconfirm>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>
    </el-tabs>

    <!-- Object Type Dialog -->
    <el-dialog v-model="otDialogVisible" :title="otForm.id && otEditing ? '编辑对象类型' : '新增对象类型'" width="600px">
      <el-form :model="otForm" label-width="100px">
        <el-form-item label="ID" required>
          <el-input v-model="otForm.id" :disabled="otEditing" placeholder="如 VehiclePart" />
        </el-form-item>
        <el-form-item label="英文名" required>
          <el-input v-model="otForm.name" />
        </el-form-item>
        <el-form-item label="中文名" required>
          <el-input v-model="otForm.name_cn" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="otForm.description" type="textarea" :rows="2" />
        </el-form-item>
        <el-form-item label="来源系统">
          <el-input v-model="otForm.source_system" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="otDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveOT">保存</el-button>
      </template>
    </el-dialog>

    <!-- Relation Type Dialog -->
    <el-dialog v-model="rtDialogVisible" :title="rtEditing ? '编辑关系类型' : '新增关系类型'" width="600px">
      <el-form :model="rtForm" label-width="100px">
        <el-form-item label="ID" required>
          <el-input v-model="rtForm.id" :disabled="rtEditing" />
        </el-form-item>
        <el-form-item label="英文名" required>
          <el-input v-model="rtForm.name" />
        </el-form-item>
        <el-form-item label="中文名" required>
          <el-input v-model="rtForm.name_cn" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="rtForm.description" type="textarea" :rows="2" />
        </el-form-item>
        <el-form-item label="基数">
          <el-select v-model="rtForm.cardinality">
            <el-option label="1:N" value="1:N" />
            <el-option label="N:M" value="N:M" />
            <el-option label="1:1" value="1:1" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="rtDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveRT">保存</el-button>
      </template>
    </el-dialog>

    <!-- Constraint Dialog -->
    <el-dialog v-model="cDialogVisible" :title="cEditing ? '编辑约束规则' : '新增约束规则'" width="600px">
      <el-form :model="cForm" label-width="100px">
        <el-form-item label="ID" required>
          <el-input v-model="cForm.id" :disabled="cEditing" placeholder="如 C-06" />
        </el-form-item>
        <el-form-item label="类别" required>
          <el-select v-model="cForm.category">
            <el-option label="完整性 (C)" value="C" />
            <el-option label="结构 (S)" value="S" />
            <el-option label="生命周期 (L)" value="L" />
          </el-select>
        </el-form-item>
        <el-form-item label="级别" required>
          <el-select v-model="cForm.severity">
            <el-option label="ERROR" value="ERROR" />
            <el-option label="WARNING" value="WARNING" />
          </el-select>
        </el-form-item>
        <el-form-item label="名称" required>
          <el-input v-model="cForm.name" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="cForm.description" type="textarea" :rows="2" />
        </el-form-item>
        <el-form-item label="规则逻辑">
          <el-input v-model="cForm.rule_logic" type="textarea" :rows="3" placeholder="SQL 查询或 RUNTIME_CHECK" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="cDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveC">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { objectTypes, relationTypes, constraints } from '../api/schema'

const activeTab = ref('objectTypes')
const loading = ref(false)
const objectTypeList = ref([])
const relationTypeList = ref([])
const constraintList = ref([])

// Object Type
const otDialogVisible = ref(false)
const otEditing = ref(false)
const otForm = ref({})

// Relation Type
const rtDialogVisible = ref(false)
const rtEditing = ref(false)
const rtForm = ref({})

// Constraint
const cDialogVisible = ref(false)
const cEditing = ref(false)
const cForm = ref({})

async function loadAll() {
  loading.value = true
  try {
    const [ot, rt, c] = await Promise.all([
      objectTypes.list(), relationTypes.list(), constraints.list()
    ])
    objectTypeList.value = ot.items
    relationTypeList.value = rt.items
    constraintList.value = c.items
  } finally {
    loading.value = false
  }
}

function openOTDialog(row) {
  otEditing.value = !!row
  otForm.value = row ? { ...row } : { id: '', name: '', name_cn: '', description: '', source_system: '' }
  otDialogVisible.value = true
}
async function saveOT() {
  try {
    if (otEditing.value) {
      await objectTypes.update(otForm.value.id, otForm.value)
    } else {
      await objectTypes.create(otForm.value)
    }
    ElMessage.success('保存成功')
    otDialogVisible.value = false
    loadAll()
  } catch (e) { ElMessage.error(e.message) }
}
async function deleteOT(id) {
  try { await objectTypes.delete(id); ElMessage.success('已删除'); loadAll() }
  catch (e) { ElMessage.error(e.message) }
}

function openRTDialog(row) {
  rtEditing.value = !!row
  rtForm.value = row ? { ...row } : { id: '', name: '', name_cn: '', description: '', cardinality: '1:N' }
  rtDialogVisible.value = true
}
async function saveRT() {
  try {
    if (rtEditing.value) {
      await relationTypes.update(rtForm.value.id, rtForm.value)
    } else {
      await relationTypes.create(rtForm.value)
    }
    ElMessage.success('保存成功')
    rtDialogVisible.value = false
    loadAll()
  } catch (e) { ElMessage.error(e.message) }
}
async function deleteRT(id) {
  try { await relationTypes.delete(id); ElMessage.success('已删除'); loadAll() }
  catch (e) { ElMessage.error(e.message) }
}

function openCDialog(row) {
  cEditing.value = !!row
  cForm.value = row ? { ...row } : { id: '', category: 'C', severity: 'WARNING', name: '', description: '', rule_logic: '' }
  cDialogVisible.value = true
}
async function saveC() {
  try {
    if (cEditing.value) {
      await constraints.update(cForm.value.id, cForm.value)
    } else {
      await constraints.create(cForm.value)
    }
    ElMessage.success('保存成功')
    cDialogVisible.value = false
    loadAll()
  } catch (e) { ElMessage.error(e.message) }
}
async function deleteC(id) {
  try { await constraints.delete(id); ElMessage.success('已删除'); loadAll() }
  catch (e) { ElMessage.error(e.message) }
}

onMounted(loadAll)
</script>

<style scoped>
.toolbar { margin-bottom: 12px; }
</style>
