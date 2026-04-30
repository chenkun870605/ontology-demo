import { createRouter, createWebHistory } from 'vue-router'
import { isAuthenticated } from '../api/index'

const routes = [
  { path: '/login', name: 'Login', component: () => import('../views/Login.vue'), meta: { public: true } },
  { path: '/', redirect: '/dashboard' },
  { path: '/dashboard', name: 'Dashboard', component: () => import('../views/Dashboard.vue'), meta: { title: '仪表盘', icon: 'Odometer' } },
  { path: '/schema', name: 'SchemaManager', component: () => import('../views/SchemaManager.vue'), meta: { title: 'Schema管理', icon: 'Setting' } },
  { path: '/objects', name: 'ObjectManager', component: () => import('../views/ObjectManager.vue'), meta: { title: '实例管理', icon: 'Coin' } },
  { path: '/relationship', name: 'RelationshipManager', component: () => import('../views/RelationshipManager.vue'), meta: { title: '关系管理', icon: 'Share' } },
  { path: '/mapping', name: 'AttributeMapping', component: () => import('../views/AttributeMapping.vue'), meta: { title: '属性映射', icon: 'Connection' } },
  { path: '/impact', name: 'ChangeImpact', component: () => import('../views/ChangeImpact.vue'), meta: { title: '变更影响分析', icon: 'Warning' } },
  { path: '/compliance', name: 'ComplianceTracker', component: () => import('../views/ComplianceTracker.vue'), meta: { title: '合规追溯', icon: 'Document' } },
  { path: '/glossary', name: 'Glossary', component: () => import('../views/Glossary.vue'), meta: { title: '术语表', icon: 'Notebook' } },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to, from, next) => {
  if (to.meta.public) return next()
  if (!isAuthenticated()) return next('/login')
  next()
})

export default router
