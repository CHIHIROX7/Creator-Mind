<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'

import AppIcon from '@/components/AppIcon.vue'
import { useAuthStore } from '@/stores/auth'

defineProps<{
  sidebarOpen: boolean
}>()

defineEmits<{
  toggleSidebar: []
}>()

const route = useRoute()
const auth = useAuthStore()

const pageTitle = computed(() => {
  return typeof route.meta.title === 'string' ? route.meta.title : 'CreatorMind'
})

const userInitial = computed(() => (auth.user?.display_name || auth.user?.username)?.slice(0, 1).toUpperCase() || '用')
</script>

<template>
  <header class="app-header sticky top-0 z-30 flex h-[4.5rem] items-center justify-between px-4 sm:px-6 lg:px-10">
    <div class="flex min-w-0 items-center gap-3">
      <button
        type="button"
        class="menu-toggle grid h-10 w-10 shrink-0 place-items-center rounded-lg lg:hidden"
        aria-label="切换导航"
        aria-controls="primary-navigation"
        :aria-expanded="sidebarOpen"
        @click="$emit('toggleSidebar')"
      >
        <AppIcon name="menu" class="h-5 w-5" />
      </button>
      <div class="min-w-0">
        <p class="header-context hidden sm:block">CREATORMIND <span>/</span> 工作空间</p>
        <h1 class="truncate text-xl font-semibold tracking-tight text-ink-950 sm:text-2xl">{{ pageTitle }}</h1>
      </div>
    </div>

    <div class="flex shrink-0 items-center gap-2 sm:gap-3">
      <div class="user-chip" :title="`当前账号：${auth.user?.username || ''}`">
        <img v-if="auth.user?.avatar_data" :src="auth.user.avatar_data" alt="个人头像" class="user-avatar object-cover" /><span v-else class="user-avatar" aria-hidden="true">{{ userInitial }}</span>
        <span class="hidden max-w-32 truncate text-sm font-medium text-ink-800 sm:inline">{{ auth.user?.display_name || auth.user?.username }}</span>
      </div>
      <button
        type="button"
        class="logout-button"
        :disabled="auth.status === 'loggingOut'"
        @click="auth.logout"
      >
        {{ auth.status === 'loggingOut' ? '正在退出' : '退出' }}
      </button>
    </div>
  </header>
</template>

<style scoped>
.app-header {
  border-bottom: 1px solid rgba(202, 213, 208, 0.8);
  background: rgba(251, 252, 250, 0.94);
  backdrop-filter: blur(12px);
}

.header-context {
  margin: 0 0 0.08rem;
  color: #8a9991;
  font-size: 1rem;
  font-weight: 650;
  letter-spacing: 0.14em;
}

.header-context span {
  padding: 0 0.2rem;
  color: #abc0b5;
}

.menu-toggle {
  border: 1px solid #d9e2de;
  color: #345b50;
  transition: color 160ms ease, background-color 160ms ease, border-color 160ms ease;
}

.menu-toggle:hover {
  border-color: #a7cbb9;
  background: #edf5f1;
  color: #183f38;
}

.user-chip {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.25rem 0.35rem 0.25rem 0.25rem;
}

.user-avatar {
  display: grid;
  width: 2rem;
  height: 2rem;
  place-items: center;
  border: 1px solid #b9d4c7;
  border-radius: 50%;
  background: #e7f2ed;
  color: #315d4f;
  font-family: 'Noto Serif SC', 'Songti SC', SimSun, serif;
  font-size: 1rem;
}

.logout-button {
  min-height: 2.25rem;
  padding: 0.4rem 0.75rem;
  border: 1px solid #d9e2de;
  border-radius: 0.5rem;
  background: transparent;
  color: #52625a;
  font-size: 1rem;
  transition: border-color 160ms ease, background-color 160ms ease, color 160ms ease;
}

.logout-button:hover:not(:disabled) {
  border-color: #b5cfc1;
  background: #eef6f2;
  color: #183f38;
}

.logout-button:disabled {
  cursor: wait;
  opacity: 0.6;
}
</style>
