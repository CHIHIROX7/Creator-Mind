<script setup lang="ts">
import { computed, onBeforeUnmount, ref } from 'vue'
import { api, request, type Source } from '@/api/client'

const props = defineProps<{ disabled: boolean; hideTrigger?: boolean }>()
const emit = defineEmits<{ change: [sources: Source[], blocked: boolean]; preview: [source: Source] }>()
interface Attachment { key: string; name: string; source?: Source; uploading: boolean; error: string }
const items = ref<Attachment[]>([])
const picker = ref<HTMLInputElement>()
const message = ref('')
let alive = true
let timer: ReturnType<typeof setTimeout> | undefined
const uploading = computed(() => items.value.some(item => item.uploading))
const canAdd = computed(() => !props.disabled && !uploading.value && items.value.length < 5)
function openPicker() { if (canAdd.value) picker.value?.click() }
defineExpose({ openPicker, canAdd })
function publish() {
  if (!alive) return
  emit('change', items.value.flatMap(item => item.source?.status === 'ready' ? [item.source] : []), items.value.some(item => item.uploading || !item.source || item.source.status !== 'ready'))
}
function label(item: Attachment) {
  if (item.uploading) return '上传中'
  if (item.error) return item.error
  return item.source?.status === 'ready' ? '可用于对话' : item.source?.status === 'failed' ? '处理失败，请移除后在素材库重试' : '正在处理，等待就绪'
}
async function poll() {
  timer = undefined
  if (!alive) return
  await Promise.all(items.value.filter(item => item.source && ['pending', 'processing'].includes(item.source.status)).map(async item => {
    try {
      const source = await request<Source>(`/sources/${encodeURIComponent(item.source!.id)}`, {}, { private: true })
      if (alive && items.value.includes(item)) { item.source = source; item.error = '' }
    } catch { if (alive && items.value.includes(item)) item.error = '状态读取失败，可点击重新检查' }
  }))
  publish()
  if (alive && items.value.some(item => item.source && ['pending', 'processing'].includes(item.source.status) && !item.error)) timer = setTimeout(poll, 2500)
}
async function select(event: Event) {
  const input = event.target as HTMLInputElement
  const files = Array.from(input.files || [])
  input.value = ''
  if (props.disabled || uploading.value) return
  message.value = ''
  for (const file of files) {
    if (items.value.length >= 5) { message.value = '每轮最多引用 5 个附件。'; break }
    if (!/\.(pdf|md|markdown|txt|png|jpe?g|webp)$/i.test(file.name)) { message.value = '支持 PDF、Markdown、TXT 和 PNG/JPEG/WebP 图片。'; continue }
    if (!file.size || file.size > 20 * 1024 * 1024) { message.value = '文件不能为空，且每个文件不能超过 20 MiB。'; continue }
    const key = crypto.randomUUID()
    items.value.push({ key, name: file.name, uploading: true, error: '' })
    publish()
    try {
      const source = await api.uploadSource(file, '')
      if (!alive) return
      const item = items.value.find(item => item.key === key)
      if (item) item.source = source
    } catch (err) {
      if (!alive) return
      const item = items.value.find(item => item.key === key)
      if (item) item.error = err instanceof Error ? err.message : '上传失败，请移除后重试'
    } finally {
      const item = items.value.find(item => item.key === key)
      if (item) item.uploading = false
      publish()
    }
  }
  if (alive && !timer) void poll()
}
function remove(key: string) { items.value = items.value.filter(item => item.key !== key); publish() }
function refresh() { if (timer) clearTimeout(timer); void poll() }
onBeforeUnmount(() => { alive = false; if (timer) clearTimeout(timer) })
</script>

<template>
  <section class="chat-attachments" aria-label="对话附件">
    <div class="attachment-heading">
      <button v-if="!hideTrigger" type="button" class="btn-secondary" :disabled="!canAdd" @click="openPicker">
        <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" class="h-5 w-5"><path d="m8 13 7-7a3 3 0 0 1 4 4L9 20a5 5 0 0 1-7-7L13 2M6 15l9-9" stroke-linecap="round" stroke-linejoin="round"/></svg>
        {{ uploading ? '正在上传附件…' : '添加附件' }}
      </button>
      <input ref="picker" class="sr-only" type="file" multiple accept=".pdf,.md,.markdown,.txt,.png,.jpg,.jpeg,.webp" aria-label="选择对话附件" :disabled="disabled || uploading" @change="select" />
      <span v-if="items.length || !hideTrigger">最多 5 个 · 每个 20 MiB</span>
    </div>
    <p v-if="message" role="alert">{{ message }}</p>
    <ul v-if="items.length" class="attachment-list">
      <li v-for="item in items" :key="item.key">
        <div class="min-w-0 flex-1"><button v-if="item.source" type="button" class="attachment-name" @click="emit('preview', item.source)">{{ item.name }}</button><span v-else class="attachment-name">{{ item.name }}</span><p role="status">{{ label(item) }}</p></div>
        <button v-if="item.error && item.source" type="button" class="attachment-action" :disabled="disabled" @click="refresh">重新检查</button>
        <button type="button" class="attachment-action" :disabled="disabled || item.uploading" :aria-label="`移除附件 ${item.name}`" @click="remove(item.key)">移除</button>
      </li>
    </ul>
    <p v-if="items.length" class="attachment-help">就绪的附件将用于检索相关片段。文件保留在素材库；移除只取消当前引用。图片需配置视觉解析服务。</p>
  </section>
</template>

<style scoped>
.chat-attachments { margin-bottom: 1rem; }
.attachment-heading { display:flex; flex-wrap:wrap; align-items:center; gap:0.75rem; }
.attachment-heading > span, .attachment-help { color:#63796a; font-size:1rem; }
.attachment-list { display:grid; gap:0.5rem; margin-top:0.75rem; }
.attachment-list li { display:flex; align-items:center; flex-wrap:wrap; gap:0.6rem; padding:0.7rem 0.8rem; border:1px solid #cdded2; border-radius:0.5rem; background:white; }
.attachment-name { display:block; max-width:100%; overflow-wrap:anywhere; text-align:left; font-size:1.125rem; color:#234d38; }
button.attachment-name:hover { text-decoration:underline; }
.attachment-list p { margin:0.25rem 0 0; font-size:1rem; color:#6d7e71; overflow-wrap:anywhere; }
.attachment-action { color:#326b4e; font-size:1rem; padding:0.35rem; }
.attachment-action:disabled { opacity:0.4; }
.attachment-help { margin-top:0.6rem; line-height:1.65; }
</style>
