<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from 'vue'
import { api, type Source } from '@/api/client'
import { useAuthStore } from '@/stores/auth'

const props = defineProps<{ source: Source }>()
const emit = defineEmits<{ close: [] }>()
const modal = ref<HTMLDialogElement>()
const loading = ref(true)
const error = ref('')
const text = ref('')
const url = ref('')
const controller = new AbortController()
const isText = props.source.content_type.startsWith('text/')
const isImage = ['image/png', 'image/jpeg', 'image/webp'].includes(props.source.content_type)
const isPdf = props.source.content_type === 'application/pdf'

async function load() {
  loading.value = true
  error.value = ''
  try {
    const file = await api.readSource(props.source.id, controller.signal)
    if (controller.signal.aborted) return
    if (url.value) URL.revokeObjectURL(url.value)
    // Preserve raw Markdown as text; never execute uploaded HTML or Markdown.
    url.value = URL.createObjectURL(new Blob([file], { type: props.source.content_type }))
    const bytes = isText ? await file.arrayBuffer() : undefined
    let content = ''
    if (bytes) {
      try { content = new TextDecoder('utf-8', { fatal: true }).decode(bytes) }
      catch { throw new Error('当前文件的文字编码暂不支持预览，请下载原文件查看。') }
    }
    if (!controller.signal.aborted) text.value = content
  } catch (err) {
    if (!controller.signal.aborted) error.value = err instanceof Error ? err.message : '素材暂时无法打开，请重试。'
  } finally {
    loading.value = false
  }
}

function download() {
  if (!url.value) return
  const link = document.createElement('a')
  link.href = url.value
  link.download = props.source.filename
  link.click()
}

const unsubscribe = useAuthStore().onPrivateReset(() => {
  controller.abort()
  text.value = ''
  if (url.value) URL.revokeObjectURL(url.value)
  url.value = ''
  emit('close')
})
onMounted(() => { modal.value?.showModal(); void load() })
onBeforeUnmount(() => {
  controller.abort()
  unsubscribe()
  if (url.value) URL.revokeObjectURL(url.value)
})
</script>

<template>
  <dialog ref="modal" aria-labelledby="source-preview-title" class="w-[calc(100%_-_2rem)] max-w-5xl rounded-2xl border border-ink-200 bg-white p-0 shadow-xl backdrop:bg-ink-950/50" @cancel.prevent="emit('close')">
    <div class="flex items-center justify-between gap-3 border-b border-ink-100 p-4 sm:p-6">
      <div class="min-w-0">
        <h2 id="source-preview-title" class="break-words text-lg font-semibold text-ink-950">{{ source.title }}</h2>
        <p class="mt-1 break-all text-xs text-ink-500">{{ source.filename }}</p>
      </div>
      <div class="flex shrink-0 gap-2">
        <button class="btn-secondary text-xs" :disabled="!url || loading" @click="download">下载原文件</button>
        <button class="btn-secondary text-xs" @click="emit('close')">关闭</button>
      </div>
    </div>
    <div class="max-h-[70vh] min-h-48 overflow-auto p-4 sm:p-6" :aria-busy="loading">
      <p v-if="loading" role="status" class="text-sm text-ink-500">正在打开素材…</p>
      <div v-else-if="error" role="alert" class="space-y-3 text-sm text-rose-700">{{ error }}
        <button class="btn-secondary" @click="load">重新读取</button>
      </div>
      <pre v-else-if="isText" class="whitespace-pre-wrap break-words font-sans text-sm leading-8 text-ink-800">{{ text }}</pre>
      <img v-else-if="isImage" :src="url" :alt="source.title" class="mx-auto max-h-[62vh] max-w-full object-contain" />
      <iframe v-else-if="isPdf" :src="url" :title="source.title + ' PDF全文'" class="h-[62vh] w-full border-0"></iframe>
      <p v-else class="text-sm text-ink-500">请下载原文件查看内容。</p>
    </div>
    <p v-if="isPdf && url" class="border-t border-ink-100 px-6 py-3 text-xs text-ink-500">浏览器未显示 PDF 时，可下载原文件阅读。</p>
  </dialog>
</template>
