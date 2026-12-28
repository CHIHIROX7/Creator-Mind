<script setup lang="ts">
import { computed, nextTick, ref, watch } from 'vue'
import type { Diagram } from '@/api/diagrams'
import { diagramNodeShapes } from '@/api/diagrams'
import { layoutSvg, shapePath, svgMarkup } from '@/utils/diagramSvg'
import { exportPng } from '@/utils/diagramExport'

const props = defineProps<{ diagram: Diagram }>()
watch(() => props.diagram, diagram => { diagram.appearance ??= {} }, { immediate: true })
const appearance = computed(() => props.diagram.appearance!)
const fontOptions = [
  { value: 'Microsoft YaHei', label: '微软雅黑' }, { value: 'SimSun', label: '宋体' },
  { value: 'KaiTi', label: '楷体' }, { value: 'SimHei', label: '黑体' },
  { value: 'Arial', label: 'Arial' }, { value: 'Georgia', label: 'Georgia' },
]
type TextKind = 'node' | 'edge' | 'title' | 'header' | 'footer' | 'label' | 'note'
function editValue(kind: TextKind, index: number) {
  if (kind === 'title') return props.diagram.title
  if (kind === 'header') return appearance.value.header_text ?? `CREATOR MIND / ${props.diagram.template === 'timeline' ? '时间线' : props.diagram.template === 'outline' ? '内容脉络' : '流程图'}`
  if (kind === 'footer') return appearance.value.footer_text ?? `来源 · ${props.diagram.source_title} / ${props.diagram.scope}`
  if (kind === 'label') return props.diagram.nodes[index].label_override ?? geometry.value.nodes[index].label
  if (kind === 'note') return props.diagram.nodes[index].note_override ?? props.diagram.nodes[index].evidence_ids.join(' ')
  return kind === 'node' ? props.diagram.nodes[index].text : props.diagram.connections?.[index]?.label || ''
}
const canvas = ref<SVGSVGElement>()
const vertical = computed(() => props.diagram.orientation === 'vertical')
const expanded = ref(false)
const selected = ref(-1)
const inlineEdit = ref<{ kind: TextKind; index: number; value: string }>()
const inlineInput = ref<HTMLTextAreaElement>()
const history = ref<string[]>([JSON.stringify(props.diagram)])
const future = ref<string[]>([])
let restoring = false
function remember() {
  const value = JSON.stringify(props.diagram)
  if (history.value.at(-1) !== value) { history.value.push(value); if (history.value.length > 40) history.value.shift(); future.value = [] }
}
watch(() => JSON.stringify(props.diagram), () => { if (!gesture && !inlineEdit.value && !restoring) remember() }, { flush: 'sync' })
function undo() {
  if (history.value.length < 2) return
  restoring = true; future.value.push(history.value.pop()!); Object.assign(props.diagram, JSON.parse(history.value.at(-1)!)); restoring = false
  selected.value = -1; selectedEdge.value = -1
}
function redo() {
  if (!future.value.length) return
  restoring = true; const value = future.value.pop()!; Object.assign(props.diagram, JSON.parse(value)); history.value.push(value); restoring = false
}
async function beginEdit(kind: TextKind, index: number) {
  end()
  inlineEdit.value = { kind, index, value: editValue(kind,index) }
  await nextTick(); inlineInput.value?.focus(); inlineInput.value?.select()
}
function commitEdit() {
  const edit = inlineEdit.value
  if (!edit) return
  const value = edit.value.trim()
  if (edit.kind === 'title' && value) props.diagram.title = value.slice(0,60)
  if (edit.kind === 'node' && value) { props.diagram.nodes[edit.index].text = value.slice(0,80); props.diagram.nodes[edit.index].status = 'needs_review' }
  if (edit.kind === 'edge') props.diagram.connections![edit.index].label = value.slice(0,100)
  if (edit.kind === 'header') appearance.value.header_text = value.slice(0,200)
  if (edit.kind === 'footer') appearance.value.footer_text = value.slice(0,1000)
  if (edit.kind === 'label') props.diagram.nodes[edit.index].label_override = value.slice(0,100)
  if (edit.kind === 'note') props.diagram.nodes[edit.index].note_override = value.slice(0,200)
  inlineEdit.value = undefined; remember()
}
const editBox = computed(() => {
  const edit = inlineEdit.value
  if (!edit || edit.kind === 'title') return { x: 48, y: 54, width: Math.min(900, geometry.value.width - 96), height: 100 }
  if (edit.kind === 'header') return { x: 48, y: 20, width: geometry.value.width - 96, height: 60 }
  if (edit.kind === 'footer') return { x: 48, y: geometry.value.height - 24 - geometry.value.footer.length * 24, width: geometry.value.width - 96, height: 100 }
  if (edit.kind === 'edge') { const e = edgeGeometry(edit.index); return { x: Math.max(0,e.x - 110), y: Math.max(0,e.y - 32), width: 220, height: 80 } }
  const b = geometry.value.nodes[edit.index]
  return { x: b.x + b.textX, y: b.y + b.textY + (edit.kind === 'label' ? 0 : edit.kind === 'note' ? 36 + b.body.length * (props.diagram.nodes[edit.index].font_size || 20) * 1.5 : 24), width: Math.max(140,b.width - 50), height: Math.max(100,b.height - 50) }
})
function canvasKey(event: KeyboardEvent) {
  if ((event.target as Element).closest('textarea,input,select')) return
  if (event.key === 'Escape') { inlineEdit.value = undefined; selected.value = -1; selectedEdge.value = -1; return }
  if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'z') { event.preventDefault(); event.shiftKey ? redo() : undo(); return }
  if (event.key === 'Enter') { event.preventDefault(); if (selected.value >= 0) void beginEdit('node',selected.value); else if (selectedEdge.value >= 0) void beginEdit('edge',selectedEdge.value); return }
  const delta = { ArrowLeft: [-1,0], ArrowRight: [1,0], ArrowUp: [0,-1], ArrowDown: [0,1] }[event.key]
  if (!delta || !active.value) return
  event.preventDefault()
  const step = event.shiftKey ? 10 : 1, b = geometry.value.nodes[selected.value]
  if (layer.value === 'text') active.value.text_offset = { x: Math.max(-600,Math.min(600,(active.value.text_offset?.x || 0) + delta[0] * step)), y: Math.max(-600,Math.min(600,(active.value.text_offset?.y || 0) + delta[1] * step)) }
  else active.value.position = { x: Math.max(24,Math.min(4000,b.x + delta[0] * step)), y: Math.max(140,Math.min(4000,b.y + delta[1] * step)) }
}

const selectedEdge = ref(-1)
const edge = computed(() => props.diagram.connections?.[selectedEdge.value])
const layer = ref<'shape' | 'text'>('shape')
const active = computed(() => props.diagram.nodes[selected.value])
const geometry = computed(() => layoutSvg(props.diagram))
function bodyBaseline(box: ReturnType<typeof layoutSvg>['nodes'][number]) {
  return Number.isFinite(box.bodyY) ? box.bodyY : (box.labelLines?.length || 1) * 26 + 44
}
function noteBaseline(box: ReturnType<typeof layoutSvg>['nodes'][number], index: number) {
  return Number.isFinite(box.noteY) ? box.noteY : bodyBaseline(box) + box.body.length * (props.diagram.nodes[index].font_size || 20) * 1.5 + 16
}
let gesture: { id: number; x: number; y: number; left: number; top: number; rx: number; ry: number; index: number; layer: 'shape' | 'text' | 'edge' | 'resize'; corner?: boolean } | undefined
function resetLayout() { props.diagram.nodes.forEach(n => { n.position = null; n.text_offset = null }); selected.value = -1; selectedEdge.value = -1; props.diagram.connections?.forEach(e => { e.bend = null }) }
function orientation(value: boolean) { props.diagram.orientation = value ? 'vertical' : 'horizontal'; resetLayout() }
function start(event: PointerEvent, index: number, part: 'shape' | 'text') {
  if (event.button !== 0) return
  event.stopPropagation()
  selectedEdge.value = -1; selected.value = index; layer.value = part
  const rect = canvas.value!.getBoundingClientRect()
  const b = geometry.value.nodes[index], n = props.diagram.nodes[index]
  gesture = { id: event.pointerId, x: event.clientX, y: event.clientY,
    left: part === 'text' ? n.text_offset?.x || 0 : b.x, top: part === 'text' ? n.text_offset?.y || 0 : b.y,
    rx: geometry.value.width / rect.width, ry: geometry.value.height / rect.height, index, layer: part }
  canvas.value!.focus({ preventScroll: true }); (event.currentTarget as Element).setPointerCapture(event.pointerId)
}
function move(event: PointerEvent) {
  if (!gesture || gesture.id !== event.pointerId) return
  const dx = (event.clientX - gesture.x) * gesture.rx, dy = (event.clientY - gesture.y) * gesture.ry
  if (Math.hypot(dx,dy) < 4) return
  if (gesture.layer === 'resize' || gesture.layer === 'shape') {
    const boxes = geometry.value.nodes.map(b => ({ x: b.x, y: b.y }))
    props.diagram.nodes.forEach((n,i) => { n.position ??= boxes[i] })
  }
  if (gesture.layer === 'resize') { const n = props.diagram.nodes[gesture.index]; n.width = Math.round(Math.max(180, Math.min(600, gesture.left + dx))); if (gesture.corner) n.height = Math.round(Math.max(120,Math.min(1800,gesture.top + dy))); return }
  if (gesture.layer === 'edge') {
    props.diagram.connections![gesture.index].bend = { x: Math.round(Math.max(0, Math.min(4000, gesture.left + dx))), y: Math.round(Math.max(0, Math.min(4000, gesture.top + dy))) }; return
  }
  const node = props.diagram.nodes[gesture.index]
  if (gesture.layer === 'text') node.text_offset = { x: Math.round(Math.max(-600, Math.min(600, gesture.left + dx))), y: Math.round(Math.max(-600, Math.min(600, gesture.top + dy))) }
  else node.position = { x: Math.round(Math.max(24, Math.min(4000, gesture.left + dx))), y: Math.round(Math.max(140, Math.min(4000, gesture.top + dy))) }
}
function resize(event: PointerEvent, index: number, corner = false) {
  start(event, index, 'shape')
  if (gesture) { gesture.layer = 'resize'; gesture.left = geometry.value.nodes[index].width; gesture.top = geometry.value.nodes[index].height; gesture.corner = corner }
}
function editTitle() { void beginEdit('title',-1) }
function end() { gesture = undefined; remember() }
function focusPart(index: number, part: 'shape' | 'text') { selectedEdge.value = -1; selected.value = index; layer.value = part }
function edgeGeometry(index: number) {
  const a = geometry.value.nodes[index], b = geometry.value.nodes[index + 1]
  const down = b.y >= a.y + a.height
  const sx = down ? a.x + a.width / 2 : a.x + (b.x >= a.x ? a.width : 0)
  const sy = down ? a.y + a.height : a.y + a.height / 2
  const ex = down ? b.x + b.width / 2 : b.x + (b.x >= a.x ? 0 : b.width)
  const ey = down ? b.y : b.y + b.height / 2
  const bend = props.diagram.connections?.[index]?.bend
  return { d: bend ? `M${sx} ${sy} Q${bend.x} ${bend.y} ${ex} ${ey}` : `M${sx} ${sy} L${ex} ${ey}`, x: bend ? (sx + 2 * bend.x + ex) / 4 : (sx + ex) / 2, y: bend ? (sy + 2 * bend.y + ey) / 4 : (sy + ey) / 2, cx: bend?.x ?? (sx + ex) / 2, cy: bend?.y ?? (sy + ey) / 2 }
}
function selectEdge(index: number) {
  props.diagram.connections ??= []
  while (props.diagram.connections.length < props.diagram.nodes.length - 1) props.diagram.connections.push({ label: '', arrow: true, dashed: false })
  selectedEdge.value = index; selected.value = -1
}
function startEdge(event: PointerEvent, index: number) {
  if (event.button !== 0) return
  event.stopPropagation(); selectEdge(index)
  const rect = canvas.value!.getBoundingClientRect(), b = edgeGeometry(index)
  gesture = { id: event.pointerId, x: event.clientX, y: event.clientY, left: b.cx, top: b.cy, rx: geometry.value.width / rect.width, ry: geometry.value.height / rect.height, index, layer: 'edge' }
  canvas.value!.focus({ preventScroll: true }); (event.currentTarget as Element).setPointerCapture(event.pointerId)
}
function editNode(index: number) { selectedEdge.value = -1; selected.value = index; layer.value = 'text'; void beginEdit('node',index) }
function editEdge(index: number) { selectEdge(index); void beginEdit('edge',index) }
const zoom = ref(100)
const error = ref('')
const valid = computed(() => props.diagram.title.trim() && props.diagram.nodes.every(n => n.text.trim()))

function downloadSvg() {
  if (!canvas.value || !valid.value) return
  const blob = new Blob([svgMarkup(canvas.value)], { type: 'image/svg+xml;charset=utf-8' })
  const url = URL.createObjectURL(blob), link = document.createElement('a')
  link.href = url; link.download = props.diagram.title.replace(/[\\/:*?"<>|]/g, '_') + '.svg'; link.click()
  setTimeout(() => URL.revokeObjectURL(url), 30000)
}
async function download() {
  if (!canvas.value || !valid.value) return
  error.value = ''
  let url = ''
  try {
    await document.fonts.ready
    const blob = new Blob([svgMarkup(canvas.value)], { type: 'image/svg+xml;charset=utf-8' })
    url = URL.createObjectURL(blob)
    const image = new Image()
    await new Promise<void>((resolve, reject) => { image.onload = () => resolve(); image.onerror = reject; image.src = url })
    const output = document.createElement('canvas')
    const scale = Math.min(2, 7600 / Math.max(geometry.value.width, geometry.value.height))
    output.width = Math.ceil(geometry.value.width * scale); output.height = Math.ceil(geometry.value.height * scale)
    output.getContext('2d')!.drawImage(image, 0, 0, output.width, output.height)
    await exportPng(output, props.diagram.title)
  } catch { error.value = 'PNG 导出失败，请重试或下载 SVG。' }
  finally { if (url) URL.revokeObjectURL(url) }
}
</script>

<template>
  <section :class="{ expanded }" class="diagram-preview panel min-w-0 space-y-4 p-5">
    <div class="flex flex-wrap items-center gap-2">
      <h3 class="panel-heading mr-auto">图解编辑器</h3>
      <button class="btn-secondary" :disabled="history.length < 2 || !!inlineEdit" @click="undo">撤销</button>
      <button class="btn-secondary" :disabled="!future.length || !!inlineEdit" @click="redo">重做</button>
      <button v-for="v in [false, true]" :key="String(v)" class="btn-secondary"
        :class="{ 'bg-brand-50 text-brand-700': vertical === v }" :aria-pressed="vertical === v"
        @click="orientation(v)">{{ v ? '竖版' : '横版' }}</button>
      <button class="btn-secondary" @click="expanded = !expanded">{{ expanded ? '收起画布' : '放大工作区' }}</button>
      <button class="btn-secondary" :disabled="!valid" @click="downloadSvg">导出 SVG</button>
      <button class="btn-primary" :disabled="!valid" @click="download">导出 PNG</button>
    </div>
    <p v-if="error" role="alert">{{ error }}</p>
    <p v-if="!valid" class="text-sm text-amber-800">请填写标题和所有节点文字后再导出。</p>
    <div class="ppt-workspace">
    <div class="ppt-stage">
    <div class="preview-zoom"><span>画布查看</span><button type="button" :disabled="zoom <= 75" aria-label="缩小预览" @click="zoom -= 25">−</button><output>{{ zoom }}%</output><button type="button" :disabled="zoom >= 200" aria-label="放大预览" @click="zoom += 25">+</button><button type="button" @click="zoom = 100">重置</button></div>
    <div class="preview-canvas-scroll overflow-auto rounded-xl bg-ink-50">
      <svg ref="canvas" xmlns="http://www.w3.org/2000/svg" :width="geometry.width" :height="geometry.height" :viewBox="`0 0 ${geometry.width} ${geometry.height}`" class="preview-canvas mx-auto" :style="{ width: zoom + '%', minWidth: vertical ? '320px' : '680px' }" :aria-label="diagram.title + ' 可编辑图解'" :font-family="(appearance.font_family || 'Microsoft YaHei') + ', sans-serif'" tabindex="0" @keydown="canvasKey" @pointermove="move" @pointerup="end" @pointercancel="end" @lostpointercapture="end">
        <defs><marker v-for="(_, i) in geometry.nodes.slice(0,-1)" :key="i" :id="`diagram-arrow-${i}`" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 Z" :fill="diagram.connections?.[i]?.color || '#34786b'" /></marker></defs>
        <rect width="100%" height="100%" :fill="appearance.background || '#f9fcf8'" @pointerdown="selected = -1; selectedEdge = -1" />
        <defs><pattern id="diagram-grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0 H0 V24" fill="none" stroke="#748c7a" stroke-opacity="0.18" /></pattern><pattern id="diagram-dots" width="20" height="20" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="#748c7a" fill-opacity="0.3" /></pattern></defs>
        <rect v-if="appearance.pattern && appearance.pattern !== 'plain'" width="100%" height="100%" :fill="`url(#diagram-${appearance.pattern})`" pointer-events="none" />
        <text x="48" y="45" font-size="15" :fill="appearance.accent_color || '#117263'" @dblclick.stop="beginEdit('header',-1)">{{ editValue('header',-1) }}</text>
        <text v-for="(line, i) in geometry.title" :key="`title-${i}`" x="48" :y="90 + i * (appearance.title_size || 32) * 1.4" :font-size="appearance.title_size || 32" font-weight="600" :fill="appearance.title_color || '#153832'" class="canvas-editable-title" role="button" tabindex="0" aria-label="编辑画布标题" @click.stop="editTitle" @keydown.enter.stop.prevent="editTitle">{{ line }}</text>
        <g v-for="(_, i) in geometry.nodes.slice(0, -1)" :key="`edge-${i}`" :aria-label="`连线 ${i + 1}`" tabindex="0" @focus="selectEdge(i)" @pointerdown="startEdge($event,i)" @dblclick="editEdge(i)">
          <path :d="edgeGeometry(i).d" fill="none" :stroke="diagram.connections?.[i]?.color || '#34786b'" :stroke-width="diagram.connections?.[i]?.line_width || 2" :stroke-dasharray="diagram.connections?.[i]?.dashed ? '8 5' : undefined" :marker-end="diagram.connections?.[i]?.arrow === false ? undefined : `url(#diagram-arrow-${i})`" />
          <path data-editor-only="true" :d="edgeGeometry(i).d" fill="none" stroke="transparent" stroke-width="18" />
          <text :x="edgeGeometry(i).x" :y="edgeGeometry(i).y - 12" text-anchor="middle" font-size="16" fill="#25594c">{{ diagram.connections?.[i]?.label }}</text>
          <circle v-if="selectedEdge === i" data-editor-only="true" :cx="edgeGeometry(i).cx" :cy="edgeGeometry(i).cy" r="7" fill="white" stroke="#34786b" stroke-width="2" />
        </g>
        <g v-for="(box, i) in geometry.nodes" :key="i" :transform="`translate(${box.x},${box.y})`" :data-node="i">
          <g :aria-label="`节点 ${i + 1} 图形`" tabindex="0" @focus="focusPart(i, 'shape')" @pointerdown="start($event, i, 'shape')">
            <rect v-if="!diagram.nodes[i].shape || ['rounded','pill'].includes(diagram.nodes[i].shape!)" :width="box.width" :height="box.height" :rx="diagram.nodes[i].shape === 'pill' ? Math.min(box.width, box.height) / 2 : 14" :fill="diagram.nodes[i].fill || '#ffffff'" :stroke="diagram.nodes[i].stroke || '#bfd0b1'" stroke-width="2" />
            <path v-else :d="shapePath(diagram.nodes[i].shape!, box.width, box.height)" :fill="diagram.nodes[i].fill || '#ffffff'" :stroke="diagram.nodes[i].stroke || '#bfd0b1'" stroke-width="2" />
          </g>
          <g :aria-label="`节点 ${i + 1} 文字`" tabindex="0" :transform="`translate(${box.textX},${box.textY})`" :fill="diagram.nodes[i].text_color || appearance.text_color || '#153832'" :font-family="diagram.nodes[i].font_family || appearance.font_family || 'Microsoft YaHei'" @focus="focusPart(i, 'text')" @pointerdown="start($event, i, 'text')" @dblclick="editNode(i)">
            <rect data-editor-only="true" x="-4" y="0" :width="Math.max(40, box.width - box.textX * 2)" :height="78 + box.body.length * (diagram.nodes[i].font_size || 20) * 1.5 + box.note.length * 22" fill="transparent" />
            <text y="18" font-size="18" font-weight="600" :fill="appearance.accent_color || '#117263'" @dblclick.stop="beginEdit('label',i)"><tspan v-for="(line,j) in (box.labelLines || [box.label])" :key="j" x="0" :y="18 + j * 26">{{ line }}</tspan></text>
            <text :font-size="diagram.nodes[i].font_size || 20" :font-weight="diagram.nodes[i].bold ? 700 : 400" :font-style="diagram.nodes[i].italic ? 'italic' : 'normal'"><tspan v-for="(line, j) in box.body" :key="j" x="0" :y="bodyBaseline(box) + j * (diagram.nodes[i].font_size || 20) * 1.5">{{ line }}</tspan></text>
            <text font-size="15" :fill="appearance.accent_color || '#117263'" @dblclick.stop="beginEdit('note',i)"><tspan v-for="(line, j) in box.note" :key="j" x="0" :y="noteBaseline(box,i) + j * 22">{{ line }}</tspan></text>
          </g>
          <rect v-if="selected === i && layer === 'shape'" data-editor-only="true" :x="box.width - 7" :y="box.height - 7" width="14" height="14" fill="white" stroke="#34786b" stroke-width="2" style="cursor:nwse-resize" @pointerdown.stop="resize($event,i,true)" />
          <rect v-if="selected === i && layer === 'shape'" data-editor-only="true" :x="box.width - 7" :y="box.height / 2 - 7" width="14" height="14" fill="white" stroke="#34786b" stroke-width="2" style="cursor:ew-resize" @pointerdown.stop="resize($event,i)" />
          <rect v-if="selected === i" data-editor-only="true" :x="layer === 'text' ? box.textX - 5 : -5" :y="layer === 'text' ? box.textY - 5 : -5" :width="layer === 'text' ? box.width - 2 * (box.textX - (diagram.nodes[i].text_offset?.x || 0)) + 10 : box.width + 10" :height="layer === 'text' ? 78 + box.body.length * (diagram.nodes[i].font_size || 20) * 1.5 : box.height + 10" fill="none" stroke="#478e6a" stroke-width="2" stroke-dasharray="6 4" pointer-events="none" />
        </g>
        <text v-for="(line, i) in geometry.footer" :key="`footer-${i}`" x="48" :y="geometry.height - 24 - (geometry.footer.length - i - 1) * 24" font-size="16" :fill="appearance.text_color || '#375b53'" @dblclick.stop="beginEdit('footer',-1)">{{ line }}</text>
        <foreignObject v-if="inlineEdit" data-editor-only="true" :x="editBox.x" :y="editBox.y" :width="editBox.width" :height="editBox.height" @pointerdown.stop>
          <textarea ref="inlineInput" v-model="inlineEdit.value" xmlns="http://www.w3.org/1999/xhtml" class="inline-text-editor" aria-label="画布文字编辑" :maxlength="inlineEdit.kind === 'node' ? 80 : inlineEdit.kind === 'title' ? 60 : inlineEdit.kind === 'footer' ? 1000 : 200" :style="{ fontSize: (inlineEdit.kind === 'node' ? diagram.nodes[inlineEdit.index].font_size || 20 : 24) + 'px' }" @blur="commitEdit" @keydown.esc.stop.prevent="inlineEdit = undefined" @keydown.enter.exact.stop.prevent="commitEdit" @keydown.stop />
        </foreignObject>
      </svg>
    </div>
    </div>
    <aside class="canvas-inspector"><h4>画布与对象属性</h4>
      <details open class="appearance-controls"><summary>背景与全局字体</summary>
        <label>背景颜色<input type="color" :value="appearance.background || '#f9fcf8'" @input="appearance.background = ($event.target as HTMLInputElement).value" /></label>
        <label>背景样式<select aria-label="背景样式" v-model="appearance.pattern"><option value="plain">纯色</option><option value="grid">方格纸</option><option value="dots">点阵</option></select></label>
        <label>全局字体<select aria-label="全局字体" :value="appearance.font_family || 'Microsoft YaHei'" @change="appearance.font_family = ($event.target as HTMLSelectElement).value"><option v-for="font in fontOptions" :key="font.value" :value="font.value">{{ font.label }}</option></select></label>
        <label>正文颜色<input type="color" :value="appearance.text_color || '#153832'" @input="appearance.text_color = ($event.target as HTMLInputElement).value" /></label>
        <label>强调颜色<input type="color" :value="appearance.accent_color || '#117263'" @input="appearance.accent_color = ($event.target as HTMLInputElement).value" /></label>
      </details>
      <details class="appearance-controls"><summary>标题与页眉页脚</summary>
        <label>标题字号<input type="number" :value="appearance.title_size || 32" min="20" max="60" @change="appearance.title_size = Math.max(20,Math.min(60,Number(($event.target as HTMLInputElement).value) || 32))" /></label>
        <label>标题颜色<input type="color" :value="appearance.title_color || '#153832'" @input="appearance.title_color = ($event.target as HTMLInputElement).value" /></label>
        <label>顶部说明<input :value="editValue('header',-1)" maxlength="200" @input="appearance.header_text = ($event.target as HTMLInputElement).value" /></label>
        <label>来源脚注<textarea :value="editValue('footer',-1)" maxlength="1000" @input="appearance.footer_text = ($event.target as HTMLTextAreaElement).value" /></label>
        <p>这些是图上的展示文字；修改脚注不会改动原始来源和证据记录。</p>
      </details>
      <label>图解标题<input v-model="diagram.title" maxlength="60" /></label>
      <label>选中节点<select v-model="selected" @change="selectedEdge = -1"><option :value="-1">点击画布节点进行编辑</option><option v-for="(node, i) in diagram.nodes" :key="i" :value="i">节点 {{ i + 1 }}</option></select></label>
      <template v-if="edge">
        <label>连线文字<input v-model="edge.label" maxlength="100" /></label>
        <label>连线颜色<input type="color" :value="edge.color || '#34786b'" @input="edge.color = ($event.target as HTMLInputElement).value" /></label>
        <label>线条粗细<input type="range" min="1" max="8" :value="edge.line_width || 2" @input="edge.line_width = Number(($event.target as HTMLInputElement).value)" /></label>
        <label>线型<select v-model="edge.dashed"><option :value="false">实线</option><option :value="true">虚线</option></select></label>
        <label>箭头<select v-model="edge.arrow"><option :value="true">显示箭头</option><option :value="false">无箭头</option></select></label>
        <button class="btn-secondary" @click="edge.bend = null">拉直连线</button>
      </template>
      <template v-if="active">
        <label>编辑对象<select v-model="layer"><option value="shape">图形</option><option value="text">文字</option></select></label>
        <p class="node-text-field">当前选择：节点 {{ selected + 1 }} 的{{ layer === 'text' ? '文字' : '图形' }}。拖动文字仅移动文字；拖动图形带动整个节点。双击正文进入文字编辑。</p>
        <label v-if="layer === 'shape'">形状<select v-model="active.shape"><option v-for="shape in diagramNodeShapes" :key="shape.value" :value="shape.value">{{ shape.label }}</option></select></label>
        <label v-if="layer === 'shape'">填充色<input type="color" :value="active.fill || '#ffffff'" @input="active.fill = ($event.target as HTMLInputElement).value" /></label>
        <label v-if="layer === 'shape'">边框色<input type="color" :value="active.stroke || '#bfd0b1'" @input="active.stroke = ($event.target as HTMLInputElement).value" /></label>
        <label v-if="layer === 'shape'">节点宽度<input type="range" min="180" max="600" step="10" :value="active.width || geometry?.nodes[selected]?.width || 240" @input="active.width = Number(($event.target as HTMLInputElement).value)" /></label>
        <label v-if="layer === 'text'">节点字体<select :value="active.font_family || ''" @change="active.font_family = ($event.target as HTMLSelectElement).value || null"><option value="">跟随全局</option><option v-for="font in fontOptions" :key="font.value" :value="font.value">{{ font.label }}</option></select></label>
        <label v-if="layer === 'text'">文字颜色<input type="color" :value="active.text_color || appearance.text_color || '#153832'" @input="active.text_color = ($event.target as HTMLInputElement).value" /></label>
        <div v-if="layer === 'text'" class="flex gap-2"><button class="btn-secondary" :aria-pressed="!!active.bold" @click="active.bold = !active.bold">加粗</button><button class="btn-secondary" :aria-pressed="!!active.italic" @click="active.italic = !active.italic">斜体</button></div>
        <label v-if="layer === 'text'">文字大小<select :value="active.font_size || 20" @change="active.font_size = Number(($event.target as HTMLSelectElement).value)"><option v-for="size in [14,16,18,20,24,28,32]" :key="size" :value="size">{{ size }} px</option></select></label>
        <label v-if="layer === 'text'">步骤标签<input :value="active.label_override ?? geometry.nodes[selected].label" maxlength="100" @input="active.label_override = ($event.target as HTMLInputElement).value" /></label>
        <label v-if="layer === 'text'">证据编号展示<input :value="active.note_override ?? active.evidence_ids.join(' ')" maxlength="200" @input="active.note_override = ($event.target as HTMLInputElement).value" /></label>
        <label v-if="layer === 'text'" class="node-text-field">节点文字<textarea aria-label="节点正文" v-model="active.text" maxlength="80" rows="2" @input="active.status = 'needs_review'" /></label>
      </template>
      <button class="btn-secondary" @click="resetLayout">恢复自动排版</button>
    </aside>
    </div>
    <p class="panel-caption">点击图上的标题即可直接输入；图形、文字和连线可分别选择与拖动；双击原位编辑文字，Enter 完成，Esc 取消；方向键微调，Shift + 方向键移动 10 像素。SVG 下载保留矢量图形与文本。切换横竖版会恢复自动排版。E 编号对应原文片段，请在分享前核对。</p>
  </section>
</template>

<style scoped>
.diagram-preview { border-color:#d0ddc4; }
.preview-zoom { display:flex; flex-wrap:wrap; align-items:center; gap:0.6rem; color:#718865; font-size:1rem; }
.preview-zoom > span { margin-right:auto; }
.preview-zoom button { min-width:2.25rem; padding:0.3rem 0.6rem; border:1px solid #d1dfc5; border-radius:0.4rem; background:#f7faf2; }
.preview-zoom button:disabled { opacity:0.35; }
.preview-canvas-scroll { max-height:70vh; border:1px solid #d5e2c9; background:#f0f5ea; }
.preview-canvas { display:block; height:auto; touch-action:none; cursor:grab; }
.diagram-preview.expanded { position:fixed; inset:1rem; z-index:80; overflow:auto; background:#fff; box-shadow:0 0 0 2rem #17382e80; }
.canvas-inspector { display:flex; flex-wrap:wrap; align-items:end; gap:0.85rem; padding:1rem; background:#f4f7ef; border:1px solid #d4dfcb; border-radius:0.6rem; }
.canvas-inspector label { display:grid; gap:0.4rem; flex:1 1 10rem; font-size:1rem; color:#405e45; }
.canvas-inspector input,.canvas-inspector select,.canvas-inspector textarea { width:100%; padding:0.6rem; border:1px solid #bdcfb5; border-radius:0.35rem; background:white; color:#223d30; font-size:1rem; }
.canvas-inspector .node-text-field { flex-basis:100%; }
@media(max-width:600px) { .diagram-preview.expanded { inset:0; border-radius:0; } }
</style>

<style scoped>
.ppt-workspace { display:grid; grid-template-columns:minmax(0,1fr) 17rem; gap:1rem; align-items:start; }
.ppt-stage { min-width:0; display:grid; gap:0.8rem; }
.canvas-inspector { display:grid; gap:0.9rem; position:sticky; top:1rem; max-height:75vh; overflow:auto; align-content:start; }
.canvas-inspector label { min-width:0; }
.canvas-inspector h4 { font-size:1.1rem; font-weight:600; color:#294e3b; }
.canvas-inspector p { font-size:0.95rem; line-height:1.7; }
.preview-canvas-scroll { min-height:30rem; max-height:76vh; padding:1.5rem; background:#e5ebe3; border-radius:0.35rem; }
.preview-canvas { box-shadow:0 3px 20px #25472b24; background:white; cursor:default; outline:none; }
.preview-canvas g[tabindex] { cursor:move; outline:none; }
.inline-text-editor { display:block; width:100%; height:100%; box-sizing:border-box; border:2px solid #36866d; border-radius:2px; padding:5px; background:#fffffffa; color:#153832; font-family:'Microsoft YaHei',sans-serif; line-height:1.5; resize:none; outline:none; }
@media(max-width:1000px) { .ppt-workspace { grid-template-columns:minmax(0,1fr); } .canvas-inspector { position:static; max-height:none; grid-template-columns:repeat(2,minmax(0,1fr)); } .canvas-inspector h4,.canvas-inspector p,.canvas-inspector .node-text-field { grid-column:1/-1; } }
@media(max-width:600px) { .canvas-inspector { grid-template-columns:minmax(0,1fr); } .preview-canvas-scroll { padding:0.5rem; } }
</style>

<style scoped>
.appearance-controls { display:grid; gap:0.7rem; border-bottom:1px solid #cfdbca; padding-bottom:0.8rem; }
.appearance-controls summary { cursor:pointer; font-weight:600; color:#365b40; }
.canvas-inspector input[type="color"] { min-height:2.8rem; padding:0.2rem; }
</style>

<style scoped>
.canvas-editable-title { cursor:text; }
.canvas-editable-title:hover,.canvas-editable-title:focus { text-decoration:underline; text-decoration-color:#97b29a; text-underline-offset:6px; outline:none; }
</style>
