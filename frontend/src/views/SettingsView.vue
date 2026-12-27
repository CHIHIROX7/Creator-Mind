<script setup lang="ts">
import PasswordForm from '@/components/PasswordForm.vue'
import { useAuthStore } from '@/stores/auth'
import { useAppStore } from '@/stores/app'

const auth = useAuthStore()
const app = useAppStore()
</script>

<template>
  <div class="mx-auto max-w-3xl space-y-6">
    <div>
      <h2 class="text-2xl font-semibold tracking-tight text-ink-950">账号设置</h2>
      <p class="mt-2 text-sm text-ink-500">管理登录账号和密码。</p>
    </div>
    <section class="panel flex flex-wrap items-center justify-between gap-4 p-6">
      <div>
        <p class="text-xs text-ink-500">当前账号</p>
        <p class="mt-2 text-lg font-semibold text-ink-950">{{ auth.user?.username }}</p>
      </div>
      <button type="button" class="btn-secondary text-xs" :disabled="app.healthLoading" @click="app.fetchHealth">
        {{ app.healthLoading ? '正在检查连接…' : app.isOnline ? '连接正常 · 重新检查' : '连接中断 · 重试' }}
      </button>
    </section>
    <PasswordForm />
    <p class="px-1 text-xs leading-6 text-ink-500">为保护创作内容，请妥善保管密码。当前页面中的草稿请在退出前复制保存。</p>
  </div>
</template>
