<script setup lang="ts">
import { useAuthStore } from '@/stores/auth'
import { useRoute } from 'vue-router'

defineProps<{
  open: boolean
}>()

defineEmits<{
  close: []
}>()

const route = useRoute()

const navItems = [
  ...(useAuthStore().user?.role === 'admin' ? [{ name: 'accounts', label: '账号管理', icon: '管' }] : []),
  { name: 'dashboard', label: '工作台', icon: '创' },
  { name: 'creation', label: '文章创作', icon: '写' },
  { name: 'works', label: '我的作品', icon: '作' },
  { name: 'library', label: '素材库', icon: '库' },
  { name: 'conversations', label: '创作助手', icon: '聊' },
]
</script>

<template>
  <aside
    class="fixed inset-y-0 left-0 z-40 flex w-72 flex-col bg-ink-950 text-white transition-transform duration-200 lg:translate-x-0"
    :class="open ? 'translate-x-0' : '-translate-x-full'"
  >
    <div class="flex h-20 items-center gap-3 border-b border-white/10 px-6">
      <div class="grid h-11 w-11 place-items-center rounded-2xl bg-brand-300 text-ink-950 shadow-[0_8px_24px_-12px_rgba(125,203,183,0.75)]">
        <svg aria-hidden="true" viewBox="0 0 32 32" class="h-7 w-7" fill="none">
          <path d="M8 5.5h10l6 6V26H8V5.5Z" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" />
          <path d="M18 5.5v6h6M12 16h8M12 20h5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" />
          <path d="m24.5 16 .8 2.2 2.2.8-2.2.8-.8 2.2-.8-2.2-2.2-.8 2.2-.8.8-2.2Z" fill="currentColor" />
        </svg>
      </div>
      <div>
        <p class="text-base font-semibold tracking-tight">CreatorMind</p>
        <p class="text-xs text-white/50">灵感有迹，创作有据</p>
      </div>
    </div>

    <div class="flex-1 overflow-y-auto px-4 py-6">
      <p class="px-3 text-[11px] font-semibold uppercase tracking-[0.2em] text-white/35">
        工作空间
      </p>
      <nav class="mt-3 space-y-1.5">
        <RouterLink
          v-for="item in navItems"
          :key="item.name"
          :to="{ name: item.name }"
          class="group flex items-center gap-3 rounded-xl px-3 py-3 transition"
          :class="
            route.name === item.name
              ? 'bg-white text-ink-950 shadow-float'
              : 'text-white/65 hover:bg-white/8 hover:text-white'
          "
          @click="$emit('close')"
        >
          <span
            class="grid h-9 w-9 shrink-0 place-items-center rounded-lg text-sm font-semibold"
            :class="
              route.name === item.name
                ? 'bg-brand-100 text-brand-800'
                : 'bg-white/10 text-white/75 group-hover:bg-white/15'
            "
          >
            {{ item.icon }}
          </span>
          <span class="min-w-0">
            <span class="block text-sm font-medium">{{ item.label }}</span>
          </span>
        </RouterLink>
      </nav>

    </div>

    <div class="border-t border-white/10 p-4">
      <RouterLink
        :to="{ name: 'settings' }"
        class="flex items-center gap-3 rounded-xl px-3 py-3 text-white/60 transition hover:bg-white/8 hover:text-white"
        @click="$emit('close')"
      >
        <span class="grid h-9 w-9 place-items-center rounded-lg bg-white/10 text-sm">设</span>
        <span>
          <span class="block text-sm font-medium">账号设置</span>
        </span>
      </RouterLink>
      <p class="mt-3 px-3 text-xs text-white/35">Research · Write · Verify</p>
    </div>
  </aside>
</template>
