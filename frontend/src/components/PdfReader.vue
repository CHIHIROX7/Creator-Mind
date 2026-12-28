<script setup lang="ts">
import { nextTick, onBeforeUnmount, onMounted, ref } from 'vue'
import type { PDFDocumentProxy, RenderTask } from 'pdfjs-dist'
const props = defineProps<{ url: string }>()
const host = ref<HTMLElement>()
const canvas = ref<HTMLCanvasElement>()
const page = ref(1)
const total = ref(0)
const loading = ref(true)
const error = ref('')
const direction = ref('forward')
let document: PDFDocumentProxy | undefined
let renderTask: RenderTask | undefined
let destroy: (() => Promise<void>) | undefined
let observer: ResizeObserver | undefined
let alive = true
let version = 0
let lastWidth = 0
async function render() {
  if (!document || !canvas.value || !host.value) return
  const current = ++version
  renderTask?.cancel()
  loading.value = true
  error.value = ''
  try {
    const pdfPage = await document.getPage(page.value)
    if (!alive || current !== version) return
    const original = pdfPage.getViewport({ scale: 1 })
    const width = Math.max(200, Math.min(host.value.clientWidth - 40, 880))
    const scale = width / original.width
    const ratio = Math.min(window.devicePixelRatio || 1, 2)
    const viewport = pdfPage.getViewport({ scale: scale * ratio })
    canvas.value.width = viewport.width
    canvas.value.height = viewport.height
    canvas.value.style.width = `${width}px`
    canvas.value.style.height = `${viewport.height / ratio}px`
    const context = canvas.value.getContext('2d')
    if (!context) throw new Error('浏览器无法显示 PDF 页面')
    renderTask = pdfPage.render({ canvasContext: context, viewport })
    await renderTask.promise
  } catch (err) {
    if (alive && current === version && !(err instanceof Error && err.name === 'RenderingCancelledException')) error.value = '此页无法显示，请下载原文件查看。'
  } finally { if (alive && current === version) loading.value = false }
}
async function turn(delta: number) {
  const target = page.value + delta
  if (loading.value || target < 1 || target > total.value) return
  direction.value = delta > 0 ? 'forward' : 'backward'
  page.value = target
  await nextTick()
  void render()
}
onMounted(async () => {
  try {
    const pdfjs = await import('pdfjs-dist')
    const worker = await import('pdfjs-dist/build/pdf.worker.min.mjs?url')
    if (!alive) return
    pdfjs.GlobalWorkerOptions.workerSrc = worker.default
    const task = pdfjs.getDocument({ url: props.url, isEvalSupported: false })
    destroy = () => task.destroy()
    document = await task.promise
    if (!alive) return
    total.value = document.numPages
    await render()
    lastWidth = host.value?.clientWidth || 0
    observer = new ResizeObserver(() => {
      const width = host.value?.clientWidth || 0
      if (width !== lastWidth) { lastWidth = width; void render() }
    })
    if (host.value) observer.observe(host.value)
  } catch { if (alive) { error.value = 'PDF 暂时无法解析，请下载原文件查看。'; loading.value = false } }
})
onBeforeUnmount(() => { alive = false; version++; observer?.disconnect(); renderTask?.cancel(); void destroy?.() })
</script>
<template>
  <section aria-label="PDF 分页阅读" class="pdf-reader">
    <div class="reader-pager">
      <button type="button" class="btn-secondary" :disabled="loading || page <= 1" @click="turn(-1)">上一页</button>
      <p role="status">原文第 {{ page }} / {{ total || '…' }} 页</p>
      <button type="button" class="btn-secondary" :disabled="loading || page >= total" @click="turn(1)">下一页</button>
    </div>
    <div ref="host" class="pdf-paper" :aria-busy="loading">
      <p v-if="error" role="alert" class="p-6 text-rose-700">{{ error }}</p>
      <p v-if="loading" role="status" class="p-4 text-brand-800">正在打开页面…</p>
      <canvas ref="canvas" :key="page" :class="['pdf-canvas', direction]" :aria-label="`PDF 原文第 ${page} 页的页面图像，完整内容可下载原文件阅读`"></canvas>
    </div>
  </section>
</template>
<style scoped>
.reader-pager { display:flex; flex-wrap:wrap; justify-content:center; align-items:center; gap:1rem; padding:1rem; }
.reader-pager p { font-size:1.0625rem; color:#526c59; }
.pdf-paper { min-height:14rem; padding:1rem 0; background:#e8eee8; overflow:auto; perspective:1400px; }
.pdf-canvas { display:block; margin:0 auto; max-width:100%; background:white; box-shadow:0 6px 20px #183f3820; transform-origin:left center; }
.pdf-canvas.forward { animation:page-open 280ms ease-out; }
.pdf-canvas.backward { animation:page-back 280ms ease-out; }
@keyframes page-open { from { opacity:0.5; transform:rotateY(-9deg); } to { opacity:1; transform:rotateY(0); } }
@keyframes page-back { from { opacity:0.5; transform:rotateY(9deg); } to { opacity:1; transform:rotateY(0); } }
</style>
