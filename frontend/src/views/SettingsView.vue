<script setup lang="ts">
import { onBeforeUnmount, ref } from 'vue'
import PasswordForm from '@/components/PasswordForm.vue'
import AppIcon from '@/components/AppIcon.vue'
import { useAuthStore } from '@/stores/auth'
import { useAppStore } from '@/stores/app'
const auth = useAuthStore()
const app = useAppStore()
const name = ref(auth.user?.display_name || '')
const avatarInput = ref<HTMLInputElement>()
const pending = ref(false)
const error = ref('')
const message = ref('')
const closing = ref(false)
const password = ref('')
const confirmation = ref('')
let alive = true
onBeforeUnmount(() => { alive = false; password.value = '' })
async function run(operation: () => Promise<void>, success: string) {
  if (pending.value) return
  pending.value = true; error.value = ''; message.value = ''
  try { await operation(); if (alive) message.value = success }
  catch (err) { if (alive) error.value = err instanceof Error ? err.message : '操作未完成，请重试。' }
  finally { if (alive) { pending.value = false; password.value = '' } }
}
function selectAvatar(event: Event) {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  input.value = ''
  if (!file) return
  if (!['image/png', 'image/jpeg', 'image/webp'].includes(file.type) || file.size > 2 * 1024 * 1024) { error.value = '请选择不超过 2 MiB 的 PNG、JPEG 或 WebP 图片。'; return }
  void run(() => auth.uploadAvatar(file), '头像已更新。')
}
function cancelClose() { closing.value = false; password.value = ''; confirmation.value = '' }
</script>

<template>
  <div class="settings-room">
    <header class="settings-heading"><div><p>个人空间 / 账号设置</p><h2>把工作台设成你的样子。</h2><span>个人资料、登录安全与账号管理。</span></div><AppIcon name="settings" class="settings-symbol" /></header>
    <p v-if="error" role="alert" class="rounded-xl bg-rose-50 p-4 text-rose-700">{{ error }}</p>
    <p v-if="message" role="status" class="rounded-xl bg-brand-50 p-4 text-brand-800">{{ message }}</p>
    <div class="settings-grid">
      <section class="profile-card panel" aria-labelledby="profile-title">
        <p class="settings-number">01 / 个人资料</p>
        <div class="profile-portrait"><img v-if="auth.user?.avatar_data" :src="auth.user.avatar_data" alt="当前个人头像" /><span v-else>{{ (auth.user?.display_name || auth.user?.username || '用').slice(0,1).toUpperCase() }}</span></div>
        <h3 id="profile-title">{{ auth.user?.display_name || auth.user?.username }}</h3><p class="profile-username">登录账号：{{ auth.user?.username }}</p>
        <div class="profile-actions"><button type="button" class="btn-secondary" :disabled="pending" @click="avatarInput?.click()">上传头像</button><button v-if="auth.user?.avatar_data" type="button" class="btn-secondary" :disabled="pending" @click="run(auth.removeAvatar, '已恢复默认头像。')">恢复默认</button></div>
        <input ref="avatarInput" type="file" class="sr-only" aria-label="选择头像图片" accept="image/png,image/jpeg,image/webp" :disabled="pending" @change="selectAvatar" />
        <p class="settings-help">PNG、JPEG、WebP · 最大 2 MiB。头像将裁切为正方形。</p>
        <form class="profile-form" @submit.prevent="run(() => auth.saveProfile(name), '昵称已保存。')"><label for="profile-name">昵称</label><input id="profile-name" v-model="name" maxlength="60" :disabled="pending" placeholder="留空则显示登录账号" /><button class="btn-primary" :disabled="pending">{{ pending ? '正在保存…' : '保存资料' }}</button></form>
      </section>
      <div class="settings-security"><div class="security-heading"><span class="settings-number">02 / 账号安全</span><button type="button" class="connection-check" :disabled="app.healthLoading" @click="app.fetchHealth"><span :class="{ online: app.isOnline }"></span>{{ app.healthLoading ? '检查中…' : app.isOnline ? '连接正常 · 重新检查' : '连接中断 · 重试' }}</button></div><PasswordForm /><p class="settings-help">修改密码后，其他登录会失效；当前浏览器保持登录。</p></div>
    </div>
    <section class="account-closure panel" aria-labelledby="closure-title"><div><p class="settings-number">03 / 账号管理</p><h3 id="closure-title">注销账号</h3><p>注销会永久删除账号、作品、对话与记忆，并使全部登录失效。请先下载需要保留的内容，并在素材库删除所有原文件。唯一可用账号不能注销。</p></div><button v-if="!closing" type="button" class="closure-trigger" :disabled="pending" @click="closing = true">申请注销</button>
      <form v-if="closing" class="closure-form" @submit.prevent="run(() => auth.closeAccount(password, confirmation), '')"><label for="closure-password">当前密码<input id="closure-password" v-model="password" type="password" autocomplete="current-password" required maxlength="128" :disabled="pending" /></label><label for="closure-confirmation">输入“注销账号”确认<input id="closure-confirmation" v-model="confirmation" required autocomplete="off" :disabled="pending" /></label><div class="closure-actions"><RouterLink :to="{ name: 'library' }" class="btn-secondary">先管理素材</RouterLink><button type="button" class="btn-secondary" :disabled="pending" @click="cancelClose">取消</button><button type="submit" class="closure-trigger" :disabled="pending || confirmation !== '注销账号' || !password">{{ pending ? '正在处理…' : '确认永久注销' }}</button></div></form>
    </section>
  </div>
</template>

<style scoped>
.settings-room { max-width:74rem; margin:auto; display:grid; gap:1.75rem; }
.settings-heading { display:flex; align-items:center; justify-content:space-between; gap:1rem; padding:1rem 0 1.75rem; border-bottom:1px solid #d1ddcc; }
.settings-heading p,.settings-number { margin:0; font-size:1rem; color:#77906e; letter-spacing:0.04em; }
.settings-heading h2 { margin:0.7rem 0; font-family:'Songti SC',SimSun,serif; font-size:clamp(2rem,3vw,2.8rem); color:#2a432d; line-height:1.35; }
.settings-heading span { font-size:1.125rem; color:#74826c; }
.settings-symbol { flex-shrink:0; width:3rem; height:3rem; color:#8ea684; }
.settings-grid { display:grid; grid-template-columns:minmax(0,0.8fr) minmax(0,1.2fr); gap:1.5rem; align-items:start; }
.profile-card { padding:1.5rem; background:#f9fcf6; border-color:#d1dfc9; }
.profile-portrait { display:grid; place-items:center; width:6.5rem; height:6.5rem; margin:1.8rem auto 1.25rem; border:5px solid white; border-radius:50%; background:#e0ecda; box-shadow:0 0 0 1px #b9ceb0; overflow:hidden; }
.profile-portrait img { width:100%; height:100%; object-fit:cover; }
.profile-portrait span { font-family:Georgia,SimSun,serif; font-size:2.8rem; color:#567749; }
.profile-card h3 { text-align:center; color:#304b2c; font-size:1.5rem; font-weight:600; overflow-wrap:anywhere; }
.profile-username { text-align:center; color:#7a8d70; margin-top:0.4rem; overflow-wrap:anywhere; font-size:1.0625rem; }
.profile-actions { display:flex; flex-wrap:wrap; justify-content:center; gap:0.6rem; margin:1.25rem 0; }
.settings-help { color:#7b8973; font-size:1.0625rem; line-height:1.75; margin-top:1rem; }
.profile-form { display:grid; gap:0.7rem; margin-top:1.5rem; padding-top:1.25rem; border-top:1px solid #d6e2cf; }
.profile-form label,.closure-form label { color:#526d45; font-size:1.125rem; }
.profile-form input,.closure-form input { display:block; width:100%; min-width:0; margin-top:0.4rem; padding:0.65rem; border:1px solid #cad8c1; border-radius:0.5rem; background:white; }
.security-heading { display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:1rem; margin-bottom:1rem; }
.connection-check { display:flex; align-items:center; gap:0.5rem; font-size:1rem; color:#6e8262; }
.connection-check span { width:0.45rem; height:0.45rem; border-radius:50%; background:#be8165; }
.connection-check span.online { background:#719d60; }
.account-closure { display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:1.5rem; padding:1.5rem; border-color:#e5d6cc; background:#fffcfa; }
.account-closure > div { flex:1; min-width:min(100%,20rem); }
.account-closure h3 { margin:0.5rem 0; font-size:1.4rem; color:#6f5042; font-weight:600; }
.account-closure p:not(.settings-number) { font-size:1.0625rem; color:#8a776a; line-height:1.8; }
.closure-trigger { padding:0.7rem 1rem; border:1px solid #ceafa0; border-radius:0.5rem; color:#994f3b; background:white; font-size:1.0625rem; }
.closure-trigger:hover:not(:disabled) { background:#fff1e9; }
.closure-trigger:disabled { opacity:0.45; cursor:not-allowed; }
.closure-form { width:100%; display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:1rem; padding-top:1.25rem; border-top:1px solid #eadbd1; }
.closure-actions { grid-column:1/-1; display:flex; flex-wrap:wrap; justify-content:flex-end; gap:0.6rem; }
@media(max-width:850px) { .settings-grid { grid-template-columns:1fr; } .settings-symbol { display:none; } }
@media(max-width:520px) { .closure-form { grid-template-columns:1fr; } }
</style>
