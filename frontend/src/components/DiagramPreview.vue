<script setup lang="ts">
import { computed, ref, watchEffect } from 'vue'
import type { Diagram } from '@/api/diagrams'
import { drawDiagram } from '@/utils/diagramLayout'
import { exportPng } from '@/utils/diagramExport'

const props = defineProps<{ diagram: Diagram }>()
const canvas = ref<HTMLCanvasElement>()
const vertical = ref(false)
const zoom = ref(100)
const error = ref('')
const valid = computed(() => props.diagram.title.trim() && props.diagram.nodes.every(n => n.text.trim()))

watchEffect(() => {
  if (!canvas.value) return
  try {
    drawDiagram(canvas.value, props.diagram, vertical.value)
    error.value = ''
  } catch {
    error.value = '预览失败，请使用支持 Canvas 的现代浏览器'
  }
}, { flush: 'post' })

async function download() {
  if (!canvas.value || !valid.value) return
  try {
    await document.fonts.ready
    if (!canvas.value) return
    drawDiagram(canvas.value, props.diagram, vertical.value)
    await exportPng(canvas.value, props.diagram.title.trim() + (vertical.value ? '-竖版' : '-横版'))
  } catch {
    error.value = 'PNG 导出失败，请检查浏览器下载权限'
  }
}
</script>

<template>
  <section class="diagram-preview panel min-w-0 space-y-4 p-5">
    <div class="flex flex-wrap items-center gap-2">
      <h3 class="panel-heading mr-auto">实时预览</h3>
      <button v-for="v in [false, true]" :key="String(v)" class="btn-secondary"
        :class="{ 'bg-brand-50 text-brand-700': vertical === v }" :aria-pressed="vertical === v"
        @click="vertical = v">{{ v ? '竖版' : '横版' }}</button>
      <button class="btn-primary" :disabled="!valid" @click="download">导出 PNG</button>
    </div>
    <p v-if="error" role="alert">{{ error }}</p>
    <p v-if="!valid" class="text-sm text-amber-800">请填写标题和所有节点文字后再导出。</p>
    <div class="preview-zoom"><span>画布查看</span><button type="button" :disabled="zoom <= 75" aria-label="缩小预览" @click="zoom -= 25">−</button><output>{{ zoom }}%</output><button type="button" :disabled="zoom >= 200" aria-label="放大预览" @click="zoom += 25">+</button><button type="button" @click="zoom = 100">重置</button></div>
    <div class="preview-canvas-scroll overflow-auto rounded-xl bg-ink-50">
      <canvas ref="canvas" class="preview-canvas mx-auto" :style="{ width: zoom + '%', minWidth: vertical ? '320px' : '680px' }"
        :aria-label="diagram.title + ' 图解预览'" role="img" />
    </div>
    <p class="panel-caption">拖动编排区的节点可同步调整图中顺序；预览缩放不影响 PNG 清晰度。E 编号对应原文片段，请在分享前核对。</p>
  </section>
</template>

<style scoped>
.diagram-preview { border-color:#d0ddc4; }
.preview-zoom { display:flex; flex-wrap:wrap; align-items:center; gap:0.6rem; color:#718865; font-size:1rem; }
.preview-zoom > span { margin-right:auto; }
.preview-zoom button { min-width:2.25rem; padding:0.3rem 0.6rem; border:1px solid #d1dfc5; border-radius:0.4rem; background:#f7faf2; }
.preview-zoom button:disabled { opacity:0.35; }
.preview-canvas-scroll { max-height:70vh; border:1px solid #d5e2c9; background:#f0f5ea; }
.preview-canvas { display:block; height:auto; }
</style>
