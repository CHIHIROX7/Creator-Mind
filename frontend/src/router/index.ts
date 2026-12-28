import { createRouter, createWebHistory } from 'vue-router'

import AppLayout from '@/layouts/AppLayout.vue'
import { useAuthStore } from '@/stores/auth'
import { safeRedirect } from './redirect'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/register', name: 'register', component: () => import('@/views/AccountsView.vue'), meta: { title: '注册' } },
    {
      path: '/login',
      name: 'login',
      component: () => import('@/views/LoginView.vue'),
      meta: { title: '登录' },
    },
    {
      path: '/',
      component: AppLayout,
      meta: { requiresAuth: true },
      children: [
        { path: 'accounts', name: 'accounts', component: () => import('@/views/AccountsView.vue'), props: { admin: true }, meta: { title: '账号管理' } },
        {
          path: '',
          name: 'dashboard',
          component: () => import('@/views/DashboardView.vue'),
          meta: { title: '创作工作台' },
        },
        {
          path: 'library',
          name: 'library',
          component: () => import('@/views/LibraryView.vue'),
          meta: { title: '作品与素材库' },
        },
        {
          path: 'community',
          name: 'community',
          component: () => import('@/views/CommunityView.vue'),
          meta: { title: '作品广场' },
        },
        {
          path: 'creation',
          name: 'creation',
          component: () => import('@/views/CreationView.vue'),
          meta: { title: '文章创作' },
        },
        {
          path: 'diagrams',
          name: 'diagrams',
          component: () => import('@/views/DiagramsView.vue'),
          meta: { title: '知识图解' },
        },
        {
          path: 'works',
          name: 'works',
          component: () => import('@/views/WorksView.vue'),
          meta: { title: '我的作品' },
        },
        {
          path: 'projects/:projectId',
          name: 'project-detail',
          component: () => import('@/views/WorksView.vue'),
          meta: { title: '创作项目' },
        },
        {
          path: 'guide',
          name: 'guide',
          component: () => import('@/views/GuideView.vue'),
          meta: { title: '互动知识导读' },
        },
        {
          path: 'conversations',
          name: 'conversations',
          component: () => import('@/views/ConversationsView.vue'),
          meta: { title: '创作对话' },
        },
        {
          path: 'settings',
          name: 'settings',
          component: () => import('@/views/SettingsView.vue'),
          meta: { title: '账号设置' },
        },
      ],
    },
    {
      path: '/:pathMatch(.*)*',
      redirect: '/',
    },
  ],
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()
  if (auth.status === 'unknown') await auth.confirmIdentity()
  if (to.meta.requiresAuth && !auth.authenticated && auth.status !== 'unavailable' && auth.status !== 'unknown') {
    return { name: 'login', query: { redirect: safeRedirect(to.fullPath, router) } }
  }
  if (to.name === 'accounts' && auth.user?.role !== 'admin') return { name: 'dashboard' }
  if (to.name === 'register' && auth.authenticated) return { name: 'dashboard' }
  if (to.name === 'login' && auth.authenticated) return safeRedirect(to.query.redirect, router)
})

router.afterEach((to) => {
  const title = typeof to.meta.title === 'string' ? to.meta.title : 'CreatorMind'
  document.title = `${title} · CreatorMind`
})

export default router
