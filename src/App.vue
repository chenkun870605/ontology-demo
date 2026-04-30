<template>
  <div v-if="$route.name === 'Login'">
    <router-view />
  </div>
  <el-container v-else class="app-container">
    <el-aside width="220px" class="app-aside">
      <div class="logo">
        <h2>本体管理平台</h2>
        <p class="subtitle">Ontology Platform</p>
      </div>
      <el-menu
        :default-active="$route.path"
        router
        background-color="#1d1e2c"
        text-color="#a3a6b4"
        active-text-color="#409eff"
      >
        <el-menu-item index="/dashboard">
          <el-icon><Odometer /></el-icon>
          <span>仪表盘</span>
        </el-menu-item>
        <el-menu-item index="/schema">
          <el-icon><Setting /></el-icon>
          <span>Schema管理</span>
        </el-menu-item>
        <el-menu-item index="/objects">
          <el-icon><Coin /></el-icon>
          <span>实例管理</span>
        </el-menu-item>
        <el-menu-item index="/relationship">
          <el-icon><Share /></el-icon>
          <span>关系管理</span>
        </el-menu-item>
        <el-menu-item index="/mapping">
          <el-icon><Connection /></el-icon>
          <span>属性映射</span>
        </el-menu-item>
        <el-menu-item index="/impact">
          <el-icon><Warning /></el-icon>
          <span>变更影响分析</span>
        </el-menu-item>
        <el-menu-item index="/compliance">
          <el-icon><Document /></el-icon>
          <span>合规追溯</span>
        </el-menu-item>
        <el-menu-item index="/glossary">
          <el-icon><Notebook /></el-icon>
          <span>术语表</span>
        </el-menu-item>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header class="app-header">
        <span class="page-title">{{ $route.meta.title }}</span>
        <div class="header-right">
          <el-tag type="info" size="small">{{ username }}</el-tag>
          <el-button text size="small" @click="handleLogout">退出</el-button>
        </div>
      </el-header>
      <el-main class="app-main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Odometer, Connection, Warning, Document, Notebook, Share, Setting, Coin } from '@element-plus/icons-vue'
import { clearToken } from './api/index'
import { getMe } from './api/auth'

const router = useRouter()
const username = ref('')

onMounted(async () => {
  try {
    const me = await getMe()
    username.value = me.username
  } catch (e) {
    // will redirect to login
  }
})

function handleLogout() {
  clearToken()
  router.push('/login')
}
</script>

<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body, #app { height: 100%; }

.app-container {
  height: 100vh;
}

.app-aside {
  background-color: #1d1e2c;
  overflow-y: auto;
}

.logo {
  padding: 20px 16px 12px;
  border-bottom: 1px solid rgba(255,255,255,0.08);
  margin-bottom: 8px;
}

.logo h2 {
  color: #fff;
  font-size: 16px;
  font-weight: 600;
  line-height: 1.4;
}

.logo .subtitle {
  color: #6b7280;
  font-size: 12px;
  margin-top: 4px;
}

.el-menu {
  border-right: none !important;
}

.el-menu-item {
  font-size: 14px;
}

.app-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid #e4e7ed;
  background: #fff;
  height: 56px;
}

.page-title {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 8px;
}

.app-main {
  background-color: #f5f7fa;
  padding: 20px;
  overflow-y: auto;
}
</style>
