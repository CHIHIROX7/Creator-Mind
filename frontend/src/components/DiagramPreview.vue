<script setup lang="ts">
import { computed, ref, watchEffect } from 'vue'
import type { Diagram } from '@/api/diagrams'
import { drawDiagram } from '@/utils/diagramLayout'
import { exportPng } from '@/utils/diagramExport'

const props = defineProps<{ diagram: Diagram }>()
const canvas = ref<HTMLCanvasElement>()
const vertical = ref(false)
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
  <section class="panel space-y-4 p-5">
    <div class="flex flex-wrap items-center gap-2">
      <h3 class="panel-heading mr-auto">实时预览</h3>
      <button v-for="v in [false, true]" :key="String(v)" class="btn-secondary"
        :class="{ 'bg-brand-50 text-brand-700': vertical === v }" :aria-pressed="vertical === v"
        @click="vertical = v">{{ v ? '竖版' : '横版' }}</button>
      <button class="btn-primary" :disabled="!valid" @click="download">导出 PNG</button>
    </div>
    <p v-if="error" role="alert">{{ error }}</p>
    <p v-if="!valid" class="text-sm text-amber-800">请填写标题和所有节点文字后再导出。</p>
    <div class="overflow-auto rounded-xl bg-ink-50">
      <canvas ref="canvas" class="mx-auto w-full" :class="vertical ? 'max-w-lg' : 'min-w-[680px]'"
        :aria-label="diagram.title + ' 图解预览'" role="img" />
    </div>
    <p class="panel-caption">图中 E 编号对应下方原文片段。待核对内容请在分享前确认。</p>
  </section>
</template>
