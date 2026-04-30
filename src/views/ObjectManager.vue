<template>
  <div>
    <div class="toolbar">
      <el-select v-model="filter.type" placeholder="对象类型" clearable style="width:160px" @change="loadObjects">
        <el-option v-for="t in typeOptions" :key="t.id" :label="t.name_cn" :value="t.id" />
      </el-select>
      <el-select v-model="filter.domain" placeholder="领域" clearable style="width:120px" @change="loadObjects">
        <el-option label="EMC" value="EMC" />
        <el-option label="电池" value="电池" />
        <el-option label="软件" value="软件" />
      </el-select>
      <el-input v-model="filter.q" placeholder="搜索..." clearable style="width:200px" @clear="loadObjects" @keyup.enter="loadObjects" />
      <el-button @click="loadObjects">搜索</el-button>
      <el-button type="primary" @click="openDialog()">新增实例</el-button>
    </div>

    <el-table :data="objectList" stripe v-loading="loading" @row-click="showDetail">
      <el-table-column prop="id" label="ID" width="120" />
      <el-table-column prop="type" label="类型" width="160">
        <template #default="{ row }">
          <el-tag size="small">{{ row.type }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="name" label="名称" show-overflow-tooltip />
      <el-table-column prop="domain" label="领域" width="80" />
      <el-table-column prop="value" label="值" show-overflow-tooltip width="200" />
      <el-table-column prop="status" label="状态" width="80">
        <template #default="{ row }">
          <el-tag :type="row.status==='active'?'success':'info'" size="small">{{ row.status }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="160">
        <template #default="{ row }">
          <el-button text size="small" @click.stop="openDialog(row)">编辑</el-button>
          <el-popconfirm title="确认删除?" @confirm="handleDelete(row.id)">
            <template #reference>
              <el-button text size="small" type="danger" @click.stop>删除</el-button>
            </template>
          </el-popconfirm>
        </template>
      </el-table-column>
    </el-table>

    <div class="total">共 {{ total }} 条</div>

    <!-- Create/Edit Dialog -->
    <el-dialog v-model="dialogVisible" :title="editing ? '编辑实例' : '新增实例'" width="600px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="ID" v-if="!editing">
          <el-input v-model="form.id" placeholder="留空自动生成" />
        </el-form-item>
        <el-form-item label="对象类型" required>
          <el-select v-model="form.type" :disabled="editing" style="width:100%">
            <el-option v-for="t in typeOptions" :key="t.id" :label="`${t.name_cn} (${t.id})`" :value="t.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="名称" required>
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item label="领域">
          <el-input v-model="form.domain" placeholder="EMC / 电池 / 软件" />
        </el-form-item>
        <el-form-item label="值">
          <el-input v-model="form.value" />
        </el-form-item>
        <el-form-item label="来源系统">
          <el-input v-model="form.source_system" />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="form.status">
            <el-option label="active" value="active" />
            <el-option label="deprecated" value="deprecated" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="save">保存</el-button>
      </template>
    </el-dialog>

    <!-- Detail Drawer -->
    <el-drawer v-model="drawerVisible" :title="detailObj?.name" size="500px">
      <template v-if="detailObj">
        <el-descriptions :column="1" border>
          <el-descriptions-item label="ID">{{ detailObj.id }}</el-descriptions-item>
          <el-descriptions-item label="类型">{{ detailObj.type }}</el-descriptions-item>
          <el-descriptions-item label="领域">{{ detailObj.domain }}</el-descriptions-item>
          <el-descriptions-item label="值">{{ detailObj.value }}</el-descriptions-item>
          <el-descriptions-item label="状态">{{ detailObj.status }}</el-descriptions-item>
          <el-descriptions-item label="来源系统">{{ detailObj.source_system }}</el-descriptions-item>
        </el-descriptions>
        <h4 style="margin:16px 0 8px">出向关系 ({{ detailObj.outgoing_relations?.length || 0 }})</h4>
        <el-table :data="detailObj.outgoing_relations" size="small" v-if="detailObj.outgoing_relations?.length">
          <el-table-column prop="relation_type" label="关系" width="100" />
          <el-table-column prop="target_id" label="目标ID" width="100" />
          <el-table-column prop="target_name" label="目标名称" show-overflow-tooltip />
          <el-table-column prop="handshake_status" label="状态" width="90" />
        </el-table>
        <h4 style="margin:16px 0 8px">入向关系 ({{ detailObj.incoming_relations?.length || 0 }})</h4>
        <el-table :data="detailObj.incoming_relations" size="small" v-if="detailObj.incoming_relations?.length">
          <el-table-column prop="relation_type" label="关系" width="100" />
          <el-table-column prop="source_id" label="源ID" width="100" />
          <el-table-column prop="source_name" label="源名称" show-overflow-tooltip />
          <el-table-column prop="handshake_status" label="状态" width="90" />
        </el-table>
      </template>
    </el-drawer>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { objects } from '../api/objects'
import { objectTypes } from '../api/schema'

const loading = ref(false)
const objectList = ref([])
const total = ref(0)
const typeOptions = ref([])
const filter = ref({ type: '', domain: '', q: '' })

const dialogVisible = ref(false)
const editing = ref(false)
const form = ref({})

const drawerVisible = ref(false)
const detailObj = ref(null)

async function loadObjects() {
  loading.value = true
  try {
    const res = await objects.list(filter.value)
    objectList.value = res.items
    total.value = res.total
  } finally {
    loading.value = false
  }
}

async function loadTypes() {
  const res = await objectTypes.list()
  typeOptions.value = res.items
}

function openDialog(row) {
  editing.value = !!row
  form.value = row ? { ...row } : { id: '', type: '', name: '', domain: '', value: '', source_system: '', status: 'active' }
  dialogVisible.value = true
}

async function save() {
  try {
    if (editing.value) {
      await objects.update(form.value.id, form.value)
    } else {
      await objects.create(form.value)
    }
    ElMessage.success('保存成功')
    dialogVisible.value = false
    loadObjects()
  } catch (e) { ElMessage.error(e.message) }
}

async function handleDelete(id) {
  try { await objects.delete(id); ElMessage.success('已删除'); loadObjects() }
  catch (e) { ElMessage.error(e.message) }
}

async function showDetail(row) {
  try {
    detailObj.value = await objects.get(row.id)
    drawerVisible.value = true
  } catch (e) { ElMessage.error(e.message) }
}

onMounted(() => { loadTypes(); loadObjects() })
</script>

<style scoped>
.toolbar { display: flex; gap: 8px; margin-bottom: 12px; flex-wrap: wrap; }
.total { margin-top: 12px; color: #909399; font-size: 13px; }
</style>
