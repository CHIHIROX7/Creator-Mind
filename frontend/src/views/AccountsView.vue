<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { request } from '@/api/client'

const props = defineProps<{ admin?: boolean }>()
interface Account { id: string; username: string; is_active: boolean; role: string; created_at: string }
const accounts = ref<Account[]>([])
const username = ref('')
const password = ref('')
const target = ref<Account>()
const pending = ref(false)
const message = ref('')
const error = ref('')
const registered = ref(false)

async function perform(action: () => Promise<void>) {
  if (pending.value) return
  pending.value = true
  error.value = message.value = ''
  try { await action() }
  catch (e) { error.value = e instanceof Error ? e.message : '服务暂时不可用，请稍后再试' }
  finally { pending.value = false }
}
async function load() {
  accounts.value = await request<Account[]>('/admin/users', {}, { private: true })
}
onMounted(() => { if (props.admin) void perform(load) })

function save() {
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
    if (props.admin) accounts.value = [row, ...accounts.value.filter(a => a.id !== row.id)]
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
  })
}
</script>

<template>
  <main :class="admin ? 'space-y-5' : 'mx-auto max-w-md px-4 py-16'">
    <section class="panel space-y-5 p-6">
      <h1 class="text-2xl font-semibold">{{ admin ? '账号管理' : '注册 CreatorMind' }}</h1>
      <form v-if="!registered" class="space-y-4" @submit.prevent="save">
        <p v-if="target">为 {{ target.username }} 重置密码</p>
        <label v-else class="block text-sm">用户名
          <input v-model.trim="username" required autocomplete="username" pattern="[A-Za-z0-9][A-Za-z0-9_\-]{2,31}"
                 class="mt-2 block w-full rounded-xl border border-ink-200 px-3 py-3" :disabled="pending" />
          <span class="text-xs text-ink-500">3–32 位英文字母、数字、下划线或短横线，以字母或数字开头。大小写不区分。</span>
        </label>
        <label class="block text-sm">新密码（15–128 个字符）
          <input v-model="password" required type="password" minlength="15" maxlength="128"
                 autocomplete="new-password" class="mt-2 block w-full rounded-xl border border-ink-200 px-3 py-3" :disabled="pending" />
        </label>
        <button class="btn-primary" :disabled="pending">{{ target ? '确认重置' : admin ? '创建普通用户' : '注册账号' }}</button>
        <button v-if="target" type="button" class="btn-secondary ml-3" :disabled="pending" @click="target = undefined; password = ''">取消</button>
      </form>
      <p v-if="message" role="status" class="text-brand-700">{{ message }}</p>
      <p v-if="error" role="alert" class="text-rose-700">{{ error }}</p>
      <RouterLink v-if="!admin" to="/login" class="block text-brand-700">前往登录 →</RouterLink>
    </section>
    <section v-if="admin" class="panel p-5">
      <button class="btn-secondary" :disabled="pending" @click="perform(load)">刷新账号列表</button>
      <article v-for="row in accounts" :key="row.id" class="flex flex-wrap items-center gap-3 border-b py-4 text-sm">
        <div class="mr-auto"><strong>{{ row.username }}</strong> · {{ row.role === 'admin' ? '管理员' : '普通用户' }} · {{ row.is_active ? '已启用' : '已停用' }}
          <p class="text-ink-500">创建于 {{ new Date(row.created_at).toLocaleString() }}</p>
        </div>
        <template v-if="row.role === 'user'">
          <button class="btn-secondary" :disabled="pending" @click="toggle(row)">{{ row.is_active ? '停用' : '启用' }}</button>
          <button class="btn-secondary" :disabled="pending" @click="target = row; password = ''; username = ''">重置密码</button>
        </template>
      </article>
    </section>
  </main>
</template>
