<script setup lang="ts">
import { nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import PasswordStrength from '@/components/PasswordStrength.vue'
import AuthShell from '@/components/AuthShell.vue'
import { request } from '@/api/client'

const props = defineProps<{ admin?: boolean }>()
interface Account { id: string; username: string; is_active: boolean; role: string; created_at: string }
const accounts = ref<Account[]>([])
const username = ref('')
const password = ref('')
const reveal = ref(false)
const directoryError = ref('')
const searching = ref(false)
const target = ref<Account>()
const pending = ref(false)
const message = ref('')
const error = ref('')
const registered = ref(false)
const query = ref('')
const statusFilter = ref('all')
const roleFilter = ref('all')
const showForm = ref(false)
const formSection = ref<HTMLElement>()
const page = ref(1)
const total = ref(0)
const counts = ref({ all: 0, active: 0, admin: 0 })
const auditCategory = ref<'login' | 'admin'>('login')
const auditPage = ref(1)
const auditTotal = ref(0)
const auditItems = ref<Array<{ id: string; action: string; actor: string; target: string; result: string; created_at: string }>>([])
const auditError = ref('')
let accountSequence = 0
let auditSequence = 0
const actionLabels: Record<string, string> = { login: '登录', create: '创建账号', reset_password: '重置密码', enable: '启用账号', disable: '停用账号' }
async function loadAudit() {
  const sequence = ++auditSequence
  auditError.value = ''
  try {
    const data = await request<{ items: typeof auditItems.value; total: number }>(`/admin/audit-events?category=${auditCategory.value}&page=${auditPage.value}`, {}, { private: true })
    if (sequence === auditSequence) { auditItems.value = data.items; auditTotal.value = data.total }
  } catch (err) { if (sequence === auditSequence) auditError.value = err instanceof Error ? err.message : '日志读取失败' }
}
onBeforeUnmount(() => { clearTimeout(filterTimer); accountSequence++; auditSequence++ })
function selectAudit(category: 'login' | 'admin') { auditCategory.value = category; auditPage.value = 1; void loadAudit() }
function changeAuditPage(delta: number) { auditPage.value += delta; void loadAudit() }
function changePage(delta: number) { page.value += delta; void perform(load) }
let filterTimer: ReturnType<typeof setTimeout> | undefined
watch([query, statusFilter, roleFilter], () => {
  if (!props.admin) return
  accountSequence++
  searching.value = true
  clearTimeout(filterTimer)
  filterTimer = setTimeout(() => { page.value = 1; void load() }, 250)
})
function resetFilters() {
  query.value = ''
  statusFilter.value = roleFilter.value = 'all'
}
async function openForm(row?: Account) {
  reveal.value = false
  target.value = row
  username.value = ''
  password.value = ''
  error.value = message.value = ''
  showForm.value = true
  await nextTick()
  formSection.value?.scrollIntoView?.({ behavior: 'smooth', block: 'start' })
  formSection.value?.querySelector('input')?.focus()
}
function closeForm() { showForm.value = false; target.value = undefined; username.value = password.value = ''; error.value = '' }


async function perform(action: () => Promise<void>) {
  if (pending.value) return
  pending.value = true
  error.value = message.value = ''
  try { await action() }
  catch (e) { error.value = e instanceof Error ? e.message : '服务暂时不可用，请稍后再试' }
  finally { pending.value = false }
}
async function load(): Promise<void> {
  const sequence = ++accountSequence
  searching.value = true
  directoryError.value = ''
  const params = new URLSearchParams({ page: String(page.value), q: query.value.trim(), status: statusFilter.value, role: roleFilter.value })
  try {
    const data = await request<{ items: Account[]; total: number; counts: typeof counts.value }>(`/admin/users-page?${params}`, {}, { private: true })
    if (sequence !== accountSequence) return
    const last = Math.max(1, Math.ceil(data.total / 10))
    if (page.value > last) { page.value = last; return load() }
    accounts.value = data.items
    total.value = data.total
    counts.value = data.counts
  } catch (err) {
    if (sequence === accountSequence) directoryError.value = err instanceof Error ? err.message : '账号读取失败'
  } finally {
    if (sequence === accountSequence) searching.value = false
  }
}
onMounted(() => { if (props.admin) { void perform(load); void loadAudit() } })

function save() {
  if (!/[A-Za-z]/.test(password.value) || !/[0-9]/.test(password.value) || !/[^\p{L}\p{N}\s]/u.test(password.value) || Array.from(password.value).length > 128) { error.value = '密码须包含英文字母、数字和特殊字符，最多 128 个字符。'; return }
  if (props.admin && !window.confirm(target.value
    ? '重置 ' + target.value.username + ' 的密码并退出所有现有会话？'
    : '创建普通用户 ' + username.value + '？')) return
  void perform(async () => {
    const reset = target.value
    const path = reset ? '/admin/users/' + reset.id : props.admin ? '/admin/users' : '/auth/register'
    const row = await request<Account>(path, {
      method: reset ? 'PATCH' : 'POST',
      body: JSON.stringify({ username: reset ? undefined : username.value, password: password.value }),
    }, { private: !!props.admin, scoped: true, csrf: true })
    password.value = username.value = ''
    target.value = undefined
    message.value = row.username + (reset ? ' 的密码已重置' : ' 账号已创建')
    if (props.admin) { showForm.value = false; await load(); void loadAudit() }
    else registered.value = true
  })
}

function toggle(row: Account) {
  const action = row.is_active ? '停用并撤销所有会话' : '启用账号'
  if (!window.confirm(row.username + ' · ' + action + '？')) return
  void perform(async () => {
    const updated = await request<Account>('/admin/users/' + row.id, {
      method: 'PATCH', body: JSON.stringify({ is_active: !row.is_active }),
    }, { private: true })
    Object.assign(row, updated)
    message.value = row.username + (row.is_active ? ' 已启用' : ' 已停用')
    await load(); void loadAudit()
  })
}
</script>

<template>
  <AuthShell mode="register" :plain="admin">
    <div :class="admin ? 'space-y-5' : 'space-y-4'">
    <header v-if="admin" class="admin-hero">
      <div><h1 class="page-main-title">账号管理</h1><p>管理成员账号与访问状态。</p></div>
      <button type="button" class="btn-primary" :disabled="pending" @click="openForm()">＋ 创建普通用户</button>
    </header>
    <div v-if="admin" class="admin-stats" aria-label="账号概览">
      <div><span>全部账号</span><strong>{{ counts.all }}</strong></div>
      <div><span>已启用</span><strong>{{ counts.active }}</strong></div>
      <div><span>已停用</span><strong>{{ counts.all - counts.active }}</strong></div>
      <div><span>管理员</span><strong>{{ counts.admin }}</strong></div>
    </div>
    <p v-if="admin && message" role="status" class="admin-notice">{{ message }}</p>
    <p v-if="admin && error && !showForm" role="alert" class="admin-error">{{ error }}</p>
    <section v-if="!admin || showForm" ref="formSection" :class="admin ? 'panel space-y-5 p-6 admin-form' : 'space-y-5'">
      <h1 class="text-2xl font-semibold">{{ admin ? target ? '重置密码' : '创建普通用户' : registered ? '注册成功' : '创建账号' }}</h1>
      <form v-if="!registered" class="space-y-4" @submit.prevent="save">
        <p v-if="target">为 {{ target.username }} 重置密码</p>
        <label v-else class="block text-sm">用户名
          <input v-model.trim="username" required autocomplete="username" pattern="[A-Za-z0-9][A-Za-z0-9_\-]{2,31}"
                 class="mt-2 block w-full rounded-xl border border-ink-200 px-3 py-3" :disabled="pending" />
          <span class="text-xs text-ink-500">3–32 位字母、数字、_ 或 -，以字母或数字开头，不区分大小写。</span>
        </label>
        <div class="text-sm">
          <label for="account-password">新密码</label>
          <div class="password-wrap">
            <input id="account-password" v-model="password" required :type="reveal ? 'text' : 'password'" maxlength="128"
                   autocomplete="new-password" class="block w-full rounded-xl border border-ink-200 py-3 pl-3 pr-20" :disabled="pending" />
            <button type="button" :aria-pressed="reveal" aria-controls="account-password" @click="reveal = !reveal">{{ reveal ? '隐藏' : '显示' }}密码</button>
          </div>
        </div>
        <PasswordStrength :password="password" />
        <button type="submit" :class="['btn-primary', !admin && 'w-full']" :disabled="pending">{{ pending ? '正在提交…' : target ? '确认重置' : admin ? '创建普通用户' : '创建账号 →' }}</button>
        <button v-if="admin" type="button" class="btn-secondary ml-3" :disabled="pending" @click="closeForm">取消</button>
      </form>
      <p v-if="message && !admin" role="status" class="text-brand-700">{{ message }}</p>
      <p v-if="error" role="alert" class="text-rose-700">{{ error }}</p>
      <RouterLink v-if="!admin" to="/login" class="block border-t border-ink-100 pt-4 text-sm text-brand-700">{{ registered ? '账号已就绪，前往登录 →' : '已有账号？前往登录 →' }}</RouterLink>
    </section>
    <section v-if="admin" class="panel admin-directory">
      <div class="directory-heading"><div><h2>成员目录</h2><p>匹配 {{ total }} 个账号 · 第 {{ page }} 页</p></div><button class="btn-secondary" :disabled="pending" @click="perform(load)">{{ pending && !showForm ? '处理中…' : '刷新列表' }}</button></div>
      <div class="directory-filters">
        <label>搜索账号<input v-model="query" type="search" placeholder="输入用户名" /></label>
        <label>账号状态<select v-model="statusFilter"><option value="all">全部状态</option><option value="active">已启用</option><option value="inactive">已停用</option></select></label>
        <label>账号角色<select v-model="roleFilter"><option value="all">全部角色</option><option value="admin">管理员</option><option value="user">普通用户</option></select></label>
      </div>
      <button v-if="query || statusFilter !== 'all' || roleFilter !== 'all'" class="reset-filter" @click="resetFilters">清除筛选</button>
      <p v-if="directoryError" class="admin-error" role="alert">{{ directoryError }}</p>
      <div v-else-if="searching" class="directory-empty" role="status">正在读取账号…</div>
      <div v-else-if="!accounts.length" class="directory-empty">没有匹配的账号，试试其他筛选条件。 </div>
      <div v-else class="directory-list">
        <article v-for="row in accounts" :key="row.id" class="directory-row">
          <div class="account-avatar" aria-hidden="true">{{ row.username.slice(0, 1).toUpperCase() }}</div>
          <div class="account-details"><div class="account-title"><strong>{{ row.username }}</strong><span class="role-badge" :class="{ 'is-admin': row.role === 'admin' }">{{ row.role === 'admin' ? '管理员' : '普通用户' }}</span><span class="status-badge" :class="{ inactive: !row.is_active }">{{ row.is_active ? '● 已启用' : '● 已停用' }}</span></div><p>创建于 {{ new Date(row.created_at).toLocaleString() }}</p></div>
          <div v-if="row.role === 'user'" class="account-actions"><button type="button" class="btn-secondary" :disabled="pending" @click="openForm(row)">重置密码</button><button type="button" class="btn-secondary" :disabled="pending" @click="toggle(row)">{{ row.is_active ? '停用' : '启用' }}</button></div>
          <span v-else class="admin-label">管理员账号</span>
        </article>
      </div>
      <div class="pagination"><button class="btn-secondary" :disabled="page <= 1 || pending" @click="changePage(-1)">上一页</button><span>第 {{ page }} 页</span><button class="btn-secondary" :disabled="page * 10 >= total || pending" @click="changePage(1)">下一页</button></div>
      <p class="directory-footnote">停用账号或重置密码会使该账号的现有登录失效。</p>
    </section>
    <section v-if="admin" class="panel admin-directory">
      <div class="directory-heading"><div><h2>安全与操作记录</h2><p>记录从功能启用后开始保存</p></div><button class="btn-secondary" @click="loadAudit">刷新记录</button></div>
      <div class="audit-tabs"><button :aria-pressed="auditCategory === 'login'" @click="selectAudit('login')">登录记录</button><button :aria-pressed="auditCategory === 'admin'" @click="selectAudit('admin')">管理员操作日志</button></div>
      <p v-if="auditError" class="admin-error" role="alert">{{ auditError }}</p>
      <p v-else-if="!auditItems.length" class="directory-empty">暂无记录</p>
      <article v-for="event in auditItems" :key="event.id" class="audit-row"><div><strong>{{ actionLabels[event.action] || event.action }}</strong><span class="audit-result" :class="{ failed: event.result === 'failed' }">{{ event.result === 'success' ? '成功' : '失败' }}</span><p>{{ event.actor }}<template v-if="event.target"> → {{ event.target }}</template></p></div><time>{{ new Date(event.created_at).toLocaleString() }}</time></article>
      <div class="pagination"><button class="btn-secondary" :disabled="auditPage <= 1" @click="changeAuditPage(-1)">上一页</button><span>第 {{ auditPage }} 页 · 共 {{ auditTotal }} 条</span><button class="btn-secondary" :disabled="auditPage * 10 >= auditTotal" @click="changeAuditPage(1)">下一页</button></div>
    </section>
    </div>
  </AuthShell>
</template>

<style scoped>
.admin-hero { display:flex; justify-content:space-between; align-items:end; gap:1.5rem; padding:1.8rem 2rem; border:1px solid #d8e3d3; border-radius:.85rem; background:linear-gradient(115deg,#edf4e9,#fbfcf7); }
.admin-hero h1 { font-family:SimSun,serif; font-size:2rem; color:#224333; margin:.35rem 0; }.admin-hero p:not(.admin-kicker) { color:#71836e; font-size:.95rem; }.admin-kicker { color:#779075; font-size:.7rem; letter-spacing:.12em; }
.admin-stats { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); border:1px solid #dfe8da; border-radius:.75rem; overflow:hidden; background:#fff; }.admin-stats div { padding:1.1rem 1.4rem; display:grid; gap:.3rem; }.admin-stats div + div { border-left:1px solid #e5ebe1; }.admin-stats span,.directory-heading p { color:#82917e; font-size:.85rem; }.admin-stats strong { color:#284e39; font-family:Georgia,serif; font-size:1.8rem; }
.admin-notice,.admin-error { padding:.75rem 1rem; border-radius:.5rem; font-size:.9rem; }.admin-notice { color:#2b6547; background:#edf7ed; }.admin-error { color:#a83b3b; background:#fff1f0; }.admin-form { scroll-margin-top:1rem; }.admin-form form { max-width:36rem; }
.admin-directory { padding:1.5rem; }.directory-heading { display:flex; justify-content:space-between; align-items:center; gap:1rem; }.directory-heading h2 { font-size:1.2rem; font-weight:600; color:#263f31; }.directory-heading p { margin-top:.3rem; }
.directory-filters { display:grid; grid-template-columns:minmax(12rem,2fr) repeat(2,minmax(8rem,1fr)); gap:1rem; margin:1.4rem 0; }.directory-filters label { display:grid; gap:.35rem; color:#6d7d68; font-size:.8rem; }.directory-filters input,.directory-filters select { width:100%; min-width:0; border:1px solid #dce5d7; border-radius:.5rem; padding:.65rem .75rem; background:#fbfcf9; color:#30493a; }.directory-filters input:focus-visible,.directory-filters select:focus-visible { outline:2px solid #8aae96; outline-offset:2px; }
.directory-list { border-top:1px solid #e5ebe1; }.directory-row { display:flex; align-items:center; gap:1rem; padding:1rem .2rem; border-bottom:1px solid #edf1e9; }.account-avatar { display:grid; place-items:center; width:2.8rem; height:2.8rem; flex:none; border-radius:.7rem; background:#eaf2e6; color:#4c7454; font-family:Georgia,serif; font-size:1.25rem; }.account-details { min-width:0; flex:1; }.account-title { display:flex; align-items:center; flex-wrap:wrap; gap:.5rem; }.account-title strong { overflow-wrap:anywhere; color:#263e31; }.account-details p { color:#95a18f; font-size:.78rem; margin-top:.25rem; }.role-badge,.status-badge { border-radius:2rem; padding:.15rem .55rem; font-size:.7rem; white-space:nowrap; }.role-badge { color:#667866; background:#f0f3ed; }.role-badge.is-admin { color:#806e46; background:#f5f0df; }.status-badge { color:#3d7652; background:#ebf5e9; }.status-badge.inactive { color:#8b9189; background:#f0f1ef; }.account-actions { display:flex; flex-wrap:wrap; gap:.5rem; }.account-actions button { font-size:.8rem; }.admin-label { font-size:.8rem; color:#a0aa9b; }.directory-empty { padding:2.5rem 1rem; text-align:center; color:#8c9b88; }.directory-footnote { margin-top:1.2rem; color:#8c9a86; font-size:.78rem; }
.pagination { display:flex; align-items:center; justify-content:flex-end; gap:.7rem; margin-top:1rem; color:#73836e; font-size:.8rem; }.pagination button:disabled { opacity:.45; }.audit-tabs { display:flex; gap:1rem; border-bottom:1px solid #e5ebe1; margin-top:1.2rem; }.audit-tabs button { padding:.65rem .2rem; color:#82917e; border-bottom:2px solid transparent; }.audit-tabs button[aria-pressed=true] { color:#28573e; border-color:#709775; }.audit-row { display:flex; justify-content:space-between; gap:1rem; border-bottom:1px solid #edf1e9; padding:1rem .2rem; font-size:.85rem; }.audit-row p,.audit-row time { color:#8c9a86; font-size:.8rem; }.audit-result { margin-left:.6rem; color:#3d7652; }.audit-result.failed { color:#a43d3d; }
@media(max-width:700px) { .admin-hero { align-items:start; flex-direction:column; padding:1.3rem; }.admin-stats { grid-template-columns:repeat(2,minmax(0,1fr)); }.admin-stats div:nth-child(3) { border-left:0; }.admin-stats div:nth-child(n+3) { border-top:1px solid #e5ebe1; }.directory-filters { grid-template-columns:1fr 1fr; }.directory-filters label:first-child { grid-column:1 / -1; }.directory-row { flex-wrap:wrap; }.account-actions { width:100%; padding-left:3.8rem; }.admin-directory { padding:1rem; } }
</style>

<style scoped>
.password-wrap { margin-top:.5rem; position:relative; }
.password-wrap button { position:absolute; inset:0 .5rem 0 auto; color:#20563d; font-size:.85rem; }
.reset-filter { color:#20563d; font-weight:600; font-size:.9rem; padding:.6rem 0; }
.audit-row > div, .directory-heading > div { min-width:0; overflow-wrap:anywhere; }
.audit-row time { flex:none; }
.account-details p,.audit-row p,.audit-row time,.directory-footnote { color:#586d60; }
@media(max-width:580px) {
  .directory-heading,.pagination,.audit-tabs { flex-wrap:wrap; }
  .audit-row { flex-direction:column; gap:.25rem; }
  .account-actions { padding-left:0; }
  .directory-filters select,.directory-filters input,.directory-filters label { min-width:0; width:100%; }
  .pagination { justify-content:center; gap:.35rem; }
  .pagination button { padding-inline:.5rem; }
}
</style>
