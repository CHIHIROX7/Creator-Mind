<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'

import { useAppStore } from '@/stores/app'
import { useAuthStore } from '@/stores/auth'

defineEmits<{
  toggleSidebar: []
}>()

const route = useRoute()
const appStore = useAppStore()
const auth = useAuthStore()

const pageTitle = computed(() => {
  return typeof route.meta.title === 'string' ? route.meta.title : 'CreatorMind'
})
</script>

<template>
  <header class="sticky top-0 z-30 flex h-[4.25rem] items-center justify-between border-b border-ink-200/70 bg-white/90 px-4 backdrop-blur-md sm:px-6 lg:px-10">
    <div class="flex items-center gap-3">
      <button
        type="button"
        class="grid h-10 w-10 place-items-center rounded-xl border border-ink-200 bg-white text-ink-600 lg:hidden"
        aria-label="打开导航"
        @click="$emit('toggleSidebar')"
      >
        <span class="text-lg">☰</span>
      </button>
      <div>
        <h1 class="text-lg font-semibold tracking-tight text-ink-950 sm:text-xl">{{ pageTitle }}</h1>
      </div>
    </div>

    <div class="flex items-center gap-2 sm:gap-3">
      <button
        type="button"
        class="hidden items-center gap-2 rounded-full border border-ink-200 bg-ink-50 px-3 py-2 text-xs font-medium text-ink-600 transition hover:border-brand-300 hover:bg-brand-50 sm:flex"
        title="重新检查连接"
        @click="appStore.fetchHealth"
      >
        <span
          class="h-2 w-2 rounded-full"
          :class="appStore.isOnline ? 'bg-emerald-500' : appStore.healthLoading ? 'animate-pulse bg-amber-400' : 'bg-rose-400'"
        ></span>
        {{ appStore.healthLoading ? '连接中' : appStore.isOnline ? '连接正常' : '连接中断' }}
      </button>
      <span class="max-w-32 truncate text-sm font-medium text-ink-800">{{ auth.user?.username }}</span>
      <button type="button" class="btn-secondary text-xs" @click="auth.logout">退出</button>
    </div>
  </header>
</template>
