<script setup lang="ts">
import { onBeforeUnmount, ref } from 'vue'
import { request } from '@/api/client'

interface Job {
  id: string; topic: string; attempt: number; created_at: string; status: string
  current_step: string; error_message?: string; has_draft: boolean
}
const props = defineProps<{ signal: AbortSignal }>()
const emit = defineEmits<{ select: [id: string] }>()
const steps: Record<string, string> = {
  cancelled: '已取消', queued: '排队中', research: '检索资料', writer: '生成文章', verification: '核查引用',
  failed: '失败', completed: '已完成',
}
const rows = ref<Job[]>([])
const visible = ref(false)
const loading = ref(false)
const error = ref('')
const page = ref(0)
let timer: ReturnType<typeof setTimeout>
let sequence = 0

async function refresh(next = page.value, job?: Job) {
  if (props.signal.aborted) return
  const cancel = job?.status === 'queued'
  if (job && !window.confirm(cancel ? '取消这项排队中的任务？' : '使用原参数重新生成这篇文章？')) return
  visible.value = loading.value = true
  error.value = ''
  clearTimeout(timer)
  const current = ++sequence
  try {
    const signal = props.signal
    const action = cancel ? 'cancel' : 'retry'
    if (job) await request('/workflow/jobs/' + job.id + '/' + action + '?attempt=' + job.attempt,
      { method: 'POST', signal }, { private: true })
    const list = await request<Job[]>('/workflow/jobs?offset=' + next * 20, { signal }, { private: true })
    if (signal.aborted || current !== sequence) return
    page.value = next
    rows.value = list
    if (visible.value && list.some(j => ['queued', 'running'].includes(j.status)))
      timer = setTimeout(() => refresh(), 2500)
  } catch (e) {
    if (current === sequence) error.value = e instanceof Error ? e.message : '任务读取失败，请刷新'
  } finally { if (current === sequence) loading.value = false }
}

function close() {
  clearTimeout(timer)
  visible.value = false
  rows.value = []
  sequence++
  loading.value = false
}
props.signal.addEventListener('abort', close, { once: true })
onBeforeUnmount(close)
defineExpose({ refresh })
</script>

<template>
  <section class="panel space-y-3 p-4 text-sm">
    <div class="flex flex-wrap items-center gap-3">
      <button class="btn-secondary" @click="visible ? close() : refresh(0)">{{ visible ? '收起任务' : '我的创作任务' }}</button>
      <span class="text-ink-500">提交后可离开页面，返回这里查看进度并导入正文。</span>
      <button v-if="visible" :disabled="loading" @click="refresh()">刷新</button>
    </div>
    <template v-if="visible">
      <p v-if="error" role="alert">{{ error }}</p>
      <p v-else-if="!rows.length">{{ loading ? '正在读取…' : '暂无任务' }}</p>
      <article v-for="job in rows" :key="job.id" class="flex flex-wrap items-center gap-3 border-t py-3">
        <div class="min-w-0 flex-1">
          <strong class="break-words">{{ job.topic }}</strong>
          <p class="text-xs text-ink-500">{{ new Date(job.created_at).toLocaleString() }} · 第 {{ job.attempt }} 次</p>
          <p v-if="job.error_message" class="text-rose-700">{{ job.error_message }}</p>
        </div>
        <span role="status">{{ steps[job.status] || steps[job.current_step] || '处理中' }}</span>
        <button v-if="job.status === 'queued'" class="btn-secondary" :disabled="loading" @click="refresh(page, job)">取消排队</button>
        <button v-if="job.status === 'failed'" class="btn-secondary" :disabled="loading" @click="refresh(page, job)">重试</button>
        <button v-if="job.has_draft" class="btn-primary" @click="emit('select', job.id)">导入正文</button>
      </article>
      <button v-if="page" :disabled="loading" @click="refresh(page - 1)">上一页</button>
      <button v-if="rows.length === 20" class="ml-4" :disabled="loading" @click="refresh(page + 1)">下一页</button>
    </template>
  </section>
</template>
