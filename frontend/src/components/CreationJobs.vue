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
const deleting = ref('')
const query = ref('')
const filter = ref('all')
const more = ref(false)
const filters = { all: '全部', active: '进行中', completed: '已完成', failed: '失败', cancelled: '已取消' }
const stages = ['research', 'writer', 'verification']
const notice = ref('')
let debounce: ReturnType<typeof setTimeout>
function search() {
  clearTimeout(timer)
  clearTimeout(debounce)
  sequence++
  loading.value = true
  debounce = setTimeout(() => refresh(0), 250)
}
function reset() {
  query.value = ''
  filter.value = 'all'
  notice.value = ''
  void refresh(0)
}
const error = ref('')
const page = ref(0)
let timer: ReturnType<typeof setTimeout>
let sequence = 0

async function refresh(next = page.value, job?: Job) {
  if (props.signal.aborted || deleting.value) return
  const cancel = job?.status === 'queued'
  if (job && !window.confirm(cancel ? '取消这项排队中的任务？' : '使用原参数重新生成这篇文章？')) return
  clearTimeout(debounce)
  visible.value = loading.value = true
  error.value = ''
  clearTimeout(timer)
  const current = ++sequence
  try {
    const signal = props.signal
    const action = cancel ? 'cancel' : 'retry'
    if (job) await request('/workflow/jobs/' + job.id + '/' + action + '?attempt=' + job.attempt,
      { method: 'POST', signal }, { private: true })
    const params = new URLSearchParams({ offset: String(next * 20), limit: '21', status: filter.value })
    if (query.value.trim()) params.set('q', query.value.trim())
    const list = await request<Job[]>('/workflow/jobs?' + params, { signal }, { private: true })
    if (signal.aborted || current !== sequence) return
    if (!list.length && next > 0) { void refresh(next - 1); return }
    const done = list.filter(j => j.status === 'completed' && rows.value.some(
      old => old.id === j.id && ['queued', 'running'].includes(old.status)))
    if (done.length) notice.value = '已完成 ' + done.length + ' 项创作，可导入正文。'
    if (job) notice.value = cancel ? '已取消排队。' : '已重新提交，请在进行中查看。'
    page.value = next
    more.value = list.length > 20
    rows.value = list.slice(0, 20)
    if (visible.value && rows.value.some(j => ['queued', 'running'].includes(j.status)))
      timer = setTimeout(() => refresh(), 2500)
  } catch (e) {
    if (current === sequence) error.value = e instanceof Error ? e.message : '任务读取失败，请刷新'
  } finally { if (current === sequence) loading.value = false }
}

async function remove(job: Job) {
  if (loading.value || deleting.value || props.signal.aborted) return
  if (!window.confirm(`删除任务「${job.topic}」及其生成结果？此操作不可恢复，已导入的正文和保存的作品不受影响。`)) return
  deleting.value = job.id
  error.value = ''
  clearTimeout(timer)
  sequence++
  try {
    await request(`/workflow/jobs/${job.id}?attempt=${job.attempt}`,
      { method: 'DELETE', signal: props.signal }, { private: true })
    if (props.signal.aborted) return
    rows.value = rows.value.filter(row => row.id !== job.id)
    deleting.value = ''
    notice.value = '任务已删除，已保存的作品不受影响。'
    await refresh(page.value)
  } catch (e) {
    if (!props.signal.aborted) error.value = e instanceof Error ? e.message : '删除失败，请重试'
  } finally {
    deleting.value = ''
  }
}

function close() {
  clearTimeout(timer)
  clearTimeout(debounce)
  notice.value = ''
  visible.value = false
  rows.value = []
  sequence++
  loading.value = false
}
props.signal.addEventListener('abort', close, { once: true })
onBeforeUnmount(close)
defineExpose({ refresh: (next = 0) => next === 0 ? reset() : refresh(next) })
</script>

<template>
  <section class="panel tasks" aria-label="创作任务">
    <div class="task-head">
      <button class="toggle" :aria-expanded="visible" @click="visible ? close() : reset()">
        <svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true">
          <circle cx="12" cy="12" r="9"/><path d="M12 6v6l4 2"/>
        </svg>
        {{ visible ? '收起任务' : '我的创作任务' }}
        <span aria-hidden="true" class="chevron"></span>
      </button>
      <span>离开页面后仍会继续生成，完成后可导入编辑器。</span>
      <button v-if="visible" class="refresh" :disabled="loading || !!deleting" @click="refresh()">刷新</button>
    </div>
    <template v-if="visible">
      <div class="task-tools">
        <div class="filters" role="group" aria-label="按任务状态筛选">
          <button v-for="(label, key) in filters" :key="key" :aria-pressed="filter === key"
                  :disabled="!!deleting" @click="filter = key; notice = ''; refresh(0)">{{ label }}</button>
        </div>
        <input v-model="query" type="search" maxlength="100" aria-label="搜索创作主题"
               placeholder="搜索创作主题" :disabled="!!deleting" @input="notice = ''; search()" @keydown.enter="refresh(0)" />
      </div>
      <p v-if="error" role="alert" class="problem">{{ error }}</p>
      <p v-else-if="notice" class="notice" role="status">{{ notice }}</p>
      <div v-if="!rows.length && !error" class="empty">
        <span v-if="loading">正在读取任务…</span>
        <template v-else-if="query || filter !== 'all'">没有匹配的任务。<button @click="reset">清除筛选</button></template>
        <span v-else>暂无任务。提交第一篇文章后，可在这里查看生成进度。</span>
      </div>
      <article v-for="job in rows" :key="job.id" class="job-row">
        <div class="job-info">
          <div class="job-title">
            <span role="status" class="badge" :class="job.status">{{ steps[job.status] || steps[job.current_step] || '处理中' }}</span>
            <strong>{{ job.topic }}</strong>
          </div>
          <p class="meta"><time :datetime="job.created_at">{{ new Date(job.created_at).toLocaleString() }}</time> · 第 {{ job.attempt }} 次</p>
          <ol v-if="job.status === 'running'" aria-label="创作进度">
            <li v-for="(step, i) in stages" :key="step" :aria-current="job.current_step === step ? 'step' : undefined"
                :class="{ passed: stages.indexOf(job.current_step) > i }">{{ steps[step] }}</li>
          </ol>
          <p v-if="job.error_message" class="problem">{{ job.error_message }}</p>
        </div>
        <div class="actions">
          <button v-if="job.status === 'queued'" class="btn-secondary" :disabled="loading || !!deleting" @click="refresh(page, job)">取消排队</button>
          <button v-if="job.status === 'failed'" class="btn-secondary" :disabled="loading || !!deleting" @click="refresh(page, job)">重试</button>
          <button v-if="job.has_draft" class="btn-primary" :disabled="!!deleting" @click="emit('select', job.id)">导入正文</button>
          <button v-if="['completed', 'failed', 'cancelled'].includes(job.status)" class="job-delete" :disabled="loading || !!deleting" @click="remove(job)">{{ deleting === job.id ? '正在删除…' : '删除任务' }}</button>
        </div>
      </article>
      <div v-if="page || more" class="pages">
        <button :disabled="!page || loading || !!deleting" @click="refresh(page - 1)">上一页</button>
        第 {{ page + 1 }} 页
        <button :disabled="!more || loading || !!deleting" @click="refresh(page + 1)">下一页</button>
      </div>
    </template>
  </section>
</template>

<style scoped>
.tasks { padding: .75rem 1.25rem; color:#244635; font-size:.94rem; min-width:0; }
.task-head,.toggle,.task-tools,.filters,.actions,.job-row,.job-title,.pages { display:flex; align-items:center; gap:.75rem; flex-wrap:wrap; }
.task-head { font-size:.88rem; color:#546b5e; }
.toggle { font-size:1rem; font-weight:650; color:#23583e; min-height:44px; }
.chevron { width:8px; height:8px; border:solid currentColor; border-width:0 1.6px 1.6px 0; transform:rotate(45deg); }
[aria-expanded=true] .chevron { transform:rotate(225deg); }
.refresh { margin-left:auto; }
.refresh,.pages button,.empty button { color:#226143; min-height:40px; font-weight:600; }
.task-tools,.job-row { border-top:1px solid #dee8df; justify-content:space-between; padding:1rem 0; }
.filters { gap:.2rem; }
.filters button { padding:.48rem .78rem; border-radius:2rem; color:#476052; }
.filters button[aria-pressed=true] { background:#20563d; color:white; }
.task-tools input { border:1px solid #cbdacf; border-radius:.65rem; padding:.6rem .85rem; max-width:100%; background:#fafcf9; }
.tasks :focus-visible { outline:2px solid #377a5c; outline-offset:3px; }
.job-info { flex:1 1 18rem; min-width:0; overflow-wrap:anywhere; }
.job-title strong { flex:1; min-width:0; font-size:1rem; line-height:1.55; }
.badge { font-size:.8rem; border-radius:2rem; padding:.25rem .65rem; background:#edf1ed; color:#526456; }
.completed,.notice { background:#e3f4e9; color:#216442; }
.running,.queued { background:#faf0d6; color:#785411; }
.failed { background:#fcebe4; color:#983e2d; }
.meta { color:#65756a; margin-top:.4rem; font-size:.84rem; }
.problem,.job-delete { color:#963e32; }
.job-delete { min-height:44px; padding:0 .5rem; }
.job-delete:hover { text-decoration:underline; }
.notice,.empty { padding:.75rem; border-radius:.6rem; overflow-wrap:anywhere; }
.empty { text-align:center; padding:2rem 0; }
.pages { justify-content:center; border-top:1px solid #dee8df; padding-top:.5rem; }
button:disabled { opacity:.55; }
ol { display:flex; gap:.4rem; margin-top:.8rem; max-width:25rem; }
li { flex:1; border-top:3px solid #dde6de; padding-top:.3rem; font-size:.8rem; color:#647569; }
li.passed { border-color:#75af89; }
li[aria-current] { border-color:#20563d; font-weight:bold; color:#20563d; }
@media(max-width:650px) {
  .tasks { padding:.65rem .9rem; }
  .task-head { gap:.3rem; }
  .task-head > span { order:3; width:100%; margin-bottom:.6rem; }
  .task-tools input { width:100%; }
  .filters button { padding:.55rem .45rem; font-size:.86rem; }
  .actions { gap:.35rem; }
  .actions button { padding:.55rem .6rem; }
}
</style>
