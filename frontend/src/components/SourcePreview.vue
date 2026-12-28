<script setup lang="ts">
import { computed, defineAsyncComponent, onBeforeUnmount, onMounted, ref } from 'vue'
import { api, type Source } from '@/api/client'
import { useAuthStore } from '@/stores/auth'

const PdfReader = defineAsyncComponent(() => import('./PdfReader.vue'))
const page = ref(0)
const continuous = ref(false)
const turnDirection = ref('page-next')
const props = defineProps<{ source: Source }>()
const emit = defineEmits<{ close: [] }>()
const modal = ref<HTMLDialogElement>()
const loading = ref(true)
const error = ref('')
const text = ref('')
const url = ref('')
const pages = computed(() => {
  const characters = Array.from(text.value)
  const result: string[] = []
  for (let i = 0; i < characters.length; i += 1200) result.push(characters.slice(i, i + 1200).join(''))
  return result.length ? result : ['']
})
function turn(delta: number) {
  if (page.value + delta < 0 || page.value + delta >= pages.value.length) return
  turnDirection.value = delta > 0 ? 'page-next' : 'page-prev'
  page.value += delta
}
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
    <div class="flex flex-wrap items-center justify-between gap-3 border-b border-ink-100 p-4 sm:p-6">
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
      <section v-else-if="isText" class="text-reader" aria-label="文档阅读器">
        <div class="reader-controls"><p>阅读分页 · 非原文页码</p><button type="button" class="btn-secondary" :aria-pressed="continuous" @click="continuous = !continuous">{{ continuous ? '分页阅读' : '连续阅读' }}</button></div>
        <pre v-if="continuous" class="reading-page whitespace-pre-wrap break-words font-sans text-sm leading-8 text-ink-800">{{ text }}</pre>
        <div v-else class="book-stage">
          <Transition :name="turnDirection" mode="out-in"><pre :key="page" class="reading-page whitespace-pre-wrap break-words font-sans text-sm leading-8 text-ink-800">{{ pages[page] }}</pre></Transition>
        </div>
        <nav v-if="!continuous" class="reader-controls" aria-label="文档翻页"><button type="button" class="btn-secondary" :disabled="page === 0" @click="turn(-1)">上一页</button><p role="status">第 {{ page + 1 }} / {{ pages.length }} 阅读页</p><button type="button" class="btn-primary" :disabled="page + 1 >= pages.length" @click="turn(1)">下一页</button></nav>
      </section>
      <img v-else-if="isImage" :src="url" :alt="source.title" class="mx-auto max-h-[62vh] max-w-full object-contain" />
      <PdfReader v-else-if="isPdf" :url="url" />
      <p v-else class="text-sm text-ink-500">请下载原文件查看内容。</p>
    </div>
    <p v-if="isPdf && url" class="border-t border-ink-100 px-6 py-3 text-xs text-ink-500">浏览器未显示 PDF 时，可下载原文件阅读。</p>
  </dialog>
</template>

<style scoped>
.reader-controls { display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:0.75rem; padding:0.8rem 0; color:#62786a; font-size:1.0625rem; }
.book-stage { perspective:1400px; background:#e9efe8; padding:clamp(0.7rem,2vw,1.5rem); border-radius:0.7rem; }
.reading-page { margin:0; min-height:24rem; padding:clamp(1rem,3vw,2.5rem); border:1px solid #dce4d9; border-left:5px solid #c5d2c2; background:#fff; box-shadow:4px 5px 0 #dce5da, 8px 10px 0 #e2e9df; overflow-wrap:anywhere; }
.page-next-enter-active,.page-prev-enter-active,.page-next-leave-active,.page-prev-leave-active { transition:transform 200ms ease,opacity 200ms ease; transform-origin:left center; }
.page-next-enter-from,.page-prev-leave-to { transform:rotateY(-10deg); opacity:0; }
.page-prev-enter-from,.page-next-leave-to { transform:rotateY(10deg); opacity:0; }
</style>
