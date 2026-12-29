<script setup lang="ts">
import { useAuthStore } from '@/stores/auth'
import { useRoute } from 'vue-router'
import AppIcon from '@/components/AppIcon.vue'

defineProps<{
  open: boolean
  collapsed?: boolean
}>()

defineEmits<{
  close: []
}>()

const route = useRoute()

const navItems = [
  ...(useAuthStore().user?.role === 'admin' ? [{ name: 'accounts', description: '账号与访问权限', label: '账号管理', icon: 'settings' } as const] : []),
  { name: 'dashboard', description: '从这里继续创作', label: '工作台', icon: 'home' },
  { name: 'creation', description: '主题、草稿与编辑', label: '文章创作', icon: 'write' },
  { name: 'works', description: '创作项目与保存的作品', label: '我的作品', icon: 'works' },
  { name: 'diagrams', description: '可编辑的流程与时间线', label: '知识图解', icon: 'diagram' },
  { name: 'guide', description: '问题、解释与依据', label: '互动导读', icon: 'guide' },
  { name: 'library', description: '文件、原文与来源', label: '素材库', icon: 'library' },
  { name: 'community', description: '发现与分享好作品', label: '作品广场', icon: 'library' },
  { name: 'conversations', description: '与创作角色讨论', label: '创作对话', icon: 'chat' },
] as const
</script>

<template>
  <aside
    id="primary-navigation"
    aria-label="主导航"
    class="app-sidebar fixed inset-y-0 left-0 z-40 flex w-72 flex-col text-white transition-transform duration-300 ease-out lg:translate-x-0"
    :class="[open ? 'translate-x-0' : '-translate-x-full', { 'desktop-collapsed': collapsed }]"
  >
    <div class="sidebar-brand">
      <div class="brand-mark" aria-hidden="true">
        <svg viewBox="0 0 32 32" class="h-7 w-7" fill="none">
          <path d="M8 5.5h10l6 6V26H8V5.5Z" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" />
          <path d="M18 5.5v6h6M12 16h8M12 20h5" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" />
          <path d="m24.5 16 .8 2.2 2.2.8-2.2.8-.8 2.2-.8-2.2-2.2-.8 2.2-.8.8-2.2Z" fill="currentColor" />
        </svg>
      </div>
      <div>
        <p class="brand-name">CreatorMind</p>
        <p class="brand-note">研究 <span>·</span> 写作 <span>·</span> 核对</p>
      </div>
    </div>

    <div class="sidebar-nav-wrap">
      <p class="sidebar-caption">创作空间</p>
      <nav class="sidebar-nav">
        <RouterLink
          v-for="item in navItems"
          :key="item.name"
          :to="{ name: item.name }"
          class="sidebar-link"
          :class="(route.name === item.name || (item.name === 'works' && route.name === 'project-detail')) ? 'sidebar-link-active' : ''"
          @click="$emit('close')"
        >
          <span class="nav-icon-box"><AppIcon :name="item.icon" class="sidebar-link-icon h-5 w-5" /></span>
          <span class="min-w-0 flex-1 nav-label">{{ item.label }}</span>
          <span v-if="(route.name === item.name || (item.name === 'works' && route.name === 'project-detail'))" class="sidebar-current-dot" aria-hidden="true"></span>
        </RouterLink>
      </nav>
    </div>

    <div class="sidebar-footer">
      <RouterLink
        :to="{ name: 'settings' }"
        class="sidebar-settings"
        :class="route.name === 'settings' ? 'sidebar-link-active' : ''"
        @click="$emit('close')"
      >
        <AppIcon name="settings" class="h-5 w-5" />
        <span>账号设置</span>
      </RouterLink>
    </div>
  </aside>
</template>

<style scoped>
.app-sidebar {
  background: #193e34;
  box-shadow: 18px 0 48px -38px rgba(8, 27, 23, 0.7);
}
@media (min-width: 1024px) {
  .app-sidebar.desktop-collapsed { transform:translateX(-100%); visibility:hidden; }
}

.sidebar-brand {
  display: flex;
  height: 6rem;
  flex: 0 0 auto;
  align-items: center;
  gap: 0.85rem;
  padding: 0 1.6rem;
  border-bottom: 1px solid rgba(255, 255, 255, 0.12);
}

.brand-mark {
  display: grid;
  width: 2.7rem;
  height: 2.7rem;
  flex: 0 0 auto;
  place-items: center;
  border: 1px solid rgba(188, 225, 212, 0.55);
  border-radius: 0.85rem;
  background: rgba(130, 190, 168, 0.15);
  color: #c9e8db;
}

.brand-name {
  margin: 0;
  font-family: Georgia, 'Times New Roman', serif;
  font-size: 1.3rem;
  font-weight: 600;
  letter-spacing: -0.035em;
}

.brand-note {
  margin: 0.25rem 0 0;
  color: rgba(240, 248, 244, 0.56);
  font-size: 1.0625rem;
  letter-spacing: 0.04em;
}

.brand-note span {
  padding: 0 0.15rem;
  color: #a1cdbb;
}

.sidebar-nav-wrap {
  flex: 1;
  overflow-y: auto;
  padding: 1.25rem 1rem;
}

.sidebar-caption {
  margin: 0 0 0.75rem;
  padding: 0 0.75rem;
  color: rgba(240, 248, 244, 0.4);
  font-size: 1rem;
  font-weight: 650;
  letter-spacing: 0.18em;
}

.sidebar-nav {
  display: grid;
  gap: 0.35rem;
}

.sidebar-link {
  position: relative;
  display: flex;
  min-height: 4.25rem;
  align-items: center;
  gap: 0.8rem;
  padding: 0.55rem 0.75rem;
  border: 1px solid transparent;
  border-radius: 0.5rem;
  color: rgba(240, 248, 244, 0.7);
  font-size: 1.375rem;
  transition: background-color 160ms ease, color 160ms ease, border-color 160ms ease, transform 160ms ease;
}

.sidebar-link-icon {
  flex: 0 0 auto;
  color: rgba(210, 233, 223, 0.72);
  transition: color 160ms ease, transform 160ms ease;
}

.sidebar-link:hover {
  border-color: rgba(255, 255, 255, 0.08);
  background: rgba(255, 255, 255, 0.07);
  color: white;
  transform: translateX(2px);
}

.sidebar-link:hover .sidebar-link-icon {
  color: #c5e5d6;
  transform: scale(1.06);
}

.sidebar-link-active,
.sidebar-link-active:hover {
  border-color: rgba(207, 235, 222, 0.25);
  background: rgba(192, 226, 209, 0.15);
  color: white;
}

.sidebar-link-active::before {
  position: absolute;
  top: 0.65rem;
  bottom: 0.65rem;
  left: -1rem;
  width: 3px;
  background: #9bd0b8;
  content: '';
}

.sidebar-link-active .sidebar-link-icon {
  color: #c5e5d6;
}

.sidebar-current-dot {
  width: 0.35rem;
  height: 0.35rem;
  border-radius: 50%;
  background: #a6d6bf;
}

.sidebar-footer {
  flex: 0 0 auto;
  padding: 1rem 1rem 1.25rem;
  border-top: 1px solid rgba(255, 255, 255, 0.12);
}

.sidebar-settings {
  display: flex;
  min-height: 2.9rem;
  align-items: center;
  gap: 0.85rem;
  padding: 0.55rem 0.75rem;
  border-radius: 0.5rem;
  color: rgba(240, 248, 244, 0.68);
  font-size: 1.25rem;
  transition: background-color 160ms ease, color 160ms ease;
}

.sidebar-settings:hover {
  background: rgba(255, 255, 255, 0.07);
  color: white;
}

.sidebar-footer-note {
  margin: 0.8rem 0 0;
  padding: 0 0.75rem;
  color: rgba(240, 248, 244, 0.38);
  font-size: 1rem;
  letter-spacing: 0.04em;
}

.sidebar-footer-note span {
  padding: 0 0.2rem;
  color: #8cbba5;
}

.sidebar-caption { display:flex; align-items:center; justify-content:space-between; color:#a4bdae; }
.sidebar-caption > span { font-family:Georgia,serif; color:#6c9480; }
.nav-icon-box { display:grid; place-items:center; width:2.6rem; height:2.6rem; flex-shrink:0; border:1px solid #8fbaa42b; border-radius:0.65rem; background:#ffffff06; transition:background-color 160ms ease; }
.nav-label { display:block; line-height:1.4; }
.nav-description { display:block; margin-top:0.15rem; color:#a5bcae; font-size:1rem; line-height:1.55; }
.sidebar-link-active .nav-icon-box { background:#b9dfc924; border-color:#b5d9c45c; }
.sidebar-link-active .nav-description { color:#c9dece; }
.sidebar-link:hover .nav-icon-box { background:#b9dfc91a; }
.sidebar-brand { background:#ffffff03; }
.sidebar-link-active { box-shadow:0 3px 12px -8px #071c14; }
</style>
