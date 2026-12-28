<script setup lang="ts">
import { ref, shallowRef, watch } from 'vue'
import type { Diagram, DiagramNode } from '@/api/diagrams'
import { diagramNodeShapes } from '@/api/diagrams'

const props = defineProps<{ diagram: Diagram }>()
const root = ref<HTMLElement>()
const announcement = ref('')
const dragging = shallowRef<DiagramNode>()
const target = shallowRef<DiagramNode>()
const before = ref(true)
const pointer = ref({ x: 0, y: 0 })
const ids = new WeakMap<DiagramNode, string>()
let nextId = 0
function nodeId(node: DiagramNode) {
  if (!ids.has(node)) ids.set(node, `node-${++nextId}`)
  return ids.get(node)!
}
let gesture: { node: DiagramNode; id: number; x: number; y: number } | undefined
function cancelDrag() { gesture = undefined; dragging.value = undefined; target.value = undefined }
watch(() => props.diagram, cancelDrag)
function startDrag(event: PointerEvent, node: DiagramNode) {
  if (!event.isPrimary || event.button !== 0) return
  gesture = { node, id: event.pointerId, x: event.clientX, y: event.clientY }
  ;(event.currentTarget as HTMLElement).setPointerCapture(event.pointerId)
}
function dragMove(event: PointerEvent) {
  if (!gesture || gesture.id !== event.pointerId) return
  if (!dragging.value && Math.hypot(event.clientX - gesture.x, event.clientY - gesture.y) < 6) return
  dragging.value = gesture.node
  pointer.value = { x: event.clientX, y: event.clientY }
  const element = document.elementFromPoint(event.clientX, event.clientY)?.closest<HTMLElement>('[data-node-id]')
  if (!element || !root.value?.contains(element)) { target.value = undefined; return }
  target.value = props.diagram.nodes.find(node => nodeId(node) === element.dataset.nodeId)
  before.value = event.clientY < element.getBoundingClientRect().top + element.getBoundingClientRect().height / 2
}
function drop(event: PointerEvent) {
  if (!gesture || gesture.id !== event.pointerId) return
  const nodes = props.diagram.nodes
  if (dragging.value && target.value && dragging.value !== target.value) {
    const from = nodes.indexOf(dragging.value)
    let to = nodes.indexOf(target.value) + (before.value ? 0 : 1)
    if (from >= 0 && to >= 0) {
      const [node] = nodes.splice(from, 1)
      if (from < to) to--
      nodes.splice(to, 0, node)
      nodes.forEach((item, i) => { item.order = i + 1 })
      announcement.value = `节点已从第 ${from + 1} 位移至第 ${to + 1} 位，预览已同步。`
    }
  }
  cancelDrag()
}

function move(i: number, delta: number) {
  const nodes = props.diagram.nodes
  if (i < 0 || i >= nodes.length || (delta && (i + delta < 0 || i + delta >= nodes.length))) return
  if (delta === 0 && nodes.length <= 1) return
  const [node] = nodes.splice(i, 1)
  if (delta) nodes.splice(i + delta, 0, node)
  nodes.forEach((item, index) => { item.order = index + 1 })
  announcement.value = delta ? `节点已移至第 ${i + delta + 1} 位，预览已同步。` : '节点已删除，预览已同步。'
}

function change(node: DiagramNode) {
  node.status = 'needs_review'
}
</script>

<template>
  <section ref="root" class="node-editor panel space-y-4 p-5">
    <div class="node-editor-heading"><div><p>02 / 节点编排</p><h3 class="panel-heading">编辑图解</h3></div><span>{{ diagram.nodes.length }} 个节点</span></div><p class="node-editor-help">拖住节点左侧的六点手柄调整顺序，预览与导出同步更新。也可聚焦手柄，用上下方向键移动。</p><p role="status" class="node-announcement">{{ announcement }}</p>
    <label class="block text-sm">图解标题
      <input v-model="diagram.title" maxlength="60" class="mt-1 w-full rounded-lg border p-2" />
    </label>
    <TransitionGroup name="node-sort" tag="div" class="node-list">
    <article v-for="(node, i) in diagram.nodes" :key="nodeId(node)" :data-node-id="nodeId(node)" class="diagram-node space-y-3" :class="{ 'is-dragging': dragging === node, 'drop-before': dragging && dragging !== node && target === node && before, 'drop-after': dragging && dragging !== node && target === node && !before }">
      <button type="button" class="node-drag-handle" :aria-label="`拖动节点 ${i + 1}，也可用上下方向键排序`" title="拖动排序；上下方向键移动" @pointerdown="startDrag($event, node)" @pointermove="dragMove" @pointerup="drop" @pointercancel="cancelDrag" @lostpointercapture="cancelDrag" @keydown.up.prevent="move(i, -1)" @keydown.down.prevent="move(i, 1)" @keydown.esc="cancelDrag"><svg aria-hidden="true" viewBox="0 0 16 24" fill="currentColor"><circle v-for="(point, n) in [[5,5],[11,5],[5,12],[11,12],[5,19],[11,19]]" :key="n" :cx="point[0]" :cy="point[1]" r="1.5" /></svg></button>
      <div class="flex flex-wrap items-center gap-3 text-sm">
        <strong>节点 {{ i + 1 }}</strong>
        <span v-if="node.status === 'needs_review'" class="rounded bg-amber-50 px-2 text-amber-800">待核对</span>
        <button class="node-action ml-auto text-brand-700 disabled:opacity-30" :aria-label="`上移节点 ${i + 1}`" :disabled="i === 0" @click="move(i, -1)">上移</button>
        <button class="node-action text-brand-700 disabled:opacity-30" :aria-label="`下移节点 ${i + 1}`" :disabled="i === diagram.nodes.length - 1" @click="move(i, 1)">下移</button>
        <button class="node-action text-rose-700 disabled:opacity-30" :aria-label="`删除节点 ${i + 1}`" :disabled="diagram.nodes.length === 1" @click="move(i, 0)">删除</button>
      </div>
      <div class="node-shape-picker" role="group" :aria-label="`节点 ${i + 1} 的形状`">
        <span>节点形状</span>
        <button v-for="shape in diagramNodeShapes" :key="shape.value" type="button"
          class="shape-choice" :class="{ selected: (node.shape || 'rounded') === shape.value }"
          :aria-pressed="(node.shape || 'rounded') === shape.value" :aria-label="shape.label"
          :title="shape.label" @click="node.shape = shape.value">
          <span class="shape-swatch" :class="`shape-${shape.value}`" aria-hidden="true"></span>
          <span>{{ shape.label }}</span>
        </button>
      </div>
      <input v-if="diagram.template === 'timeline'" v-model="node.time" :aria-label="'节点时间 ' + (i + 1)"
        maxlength="24" class="w-full rounded-lg border p-2" placeholder="时间待核对" @input="change(node)" />
      <textarea v-model="node.text" :aria-label="'节点文字 ' + (i + 1)" rows="2" maxlength="80"
        class="w-full rounded-lg border p-2" @input="change(node)" />
      <details :key="node.evidence_ids.join('-') + i" class="text-sm">
        <summary class="cursor-pointer text-brand-700">查看证据 {{ node.evidence_ids.join(' · ') || '（未匹配）' }}</summary>
        <p v-if="!node.evidence_ids.length" class="mt-2">没有匹配的证据，请核对原始来源「{{ diagram.source_title }}」。</p>
        <blockquote v-for="e in diagram.evidence.filter(item => node.evidence_ids.includes(item.id))"
          :key="e.id" class="my-2 max-h-52 overflow-auto whitespace-pre-wrap break-words rounded-lg bg-ink-50 p-3">
          <strong class="mb-1 block">{{ e.id }} · {{ e.location }}</strong><a v-if="e.source_url" :href="e.source_url" target="_blank" rel="noopener noreferrer" class="mb-1 block underline">查看原网页 ↗</a>{{ e.excerpt }}
        </blockquote>
      </details>
    </article>
    </TransitionGroup>
    <div v-if="dragging" class="drag-indicator" :style="{ left: `min(${pointer.x + 14}px, calc(100vw - 190px))`, top: pointer.y + 16 + 'px' }" aria-hidden="true">正在移动 · 节点 {{ diagram.nodes.indexOf(dragging) + 1 }}</div>
  </section>
</template>

<style scoped>
.node-editor { border-color:#cfddc5; }
.node-editor-heading { display:flex; align-items:center; justify-content:space-between; gap:1rem; }
.node-editor-heading p,.node-editor-heading > span { font-size:1rem; color:#7b926b; }
.node-editor-heading h3 { margin-top:0.4rem; }
.node-editor-help { font-size:1.0625rem; line-height:1.75; color:#718766; }
.node-announcement { font-size:1rem; color:#3b784d; }
.node-announcement:empty { display:none; }
.node-list { display:grid; gap:1rem; }
.diagram-node { position:relative; padding:1.1rem 1rem 1.1rem 3.4rem; border:1px solid #d6e1cd; border-left:3px solid #abc399; border-radius:0.65rem; background:#fbfdf8; transition:box-shadow 160ms ease,border-color 160ms ease,opacity 160ms ease; }
.diagram-node.is-dragging { opacity:0.45; border-style:dashed; background:#eaf3e1; }
.diagram-node.drop-before::before,.diagram-node.drop-after::after { content:'松开，放在这里'; position:absolute; left:0; right:0; z-index:2; height:3px; background:#4b9164; color:#326344; font-size:1rem; line-height:1.8; box-shadow:0 0 0 3px #e2efdb; }
.diagram-node.drop-before::before { top:-0.6rem; }
.diagram-node.drop-after::after { bottom:-0.6rem; }
.node-drag-handle { position:absolute; top:1rem; left:0.5rem; display:grid; place-items:center; width:2.25rem; height:2.75rem; border:1px solid #d5e1cc; border-radius:0.4rem; background:white; color:#78966b; cursor:grab; touch-action:none; user-select:none; }
.node-drag-handle:active { cursor:grabbing; color:#326344; background:#e5f0dc; }
.node-drag-handle svg { width:1rem; height:1.5rem; }
.node-action { padding:0.3rem 0.5rem; border:1px solid #d8e4d0; border-radius:0.35rem; background:white; font-size:1rem; }
.node-action:hover:not(:disabled) { background:#eaf3e0; }
.node-shape-picker { display:flex; flex-wrap:wrap; align-items:center; gap:0.5rem; padding:0.7rem; border:1px solid #e1e8d9; border-radius:0.55rem; background:#f7f9f2; }
.node-shape-picker > span { margin-right:0.2rem; color:#62785a; font-size:0.95rem; }
.shape-choice { display:flex; align-items:center; gap:0.45rem; min-height:2.4rem; padding:0.35rem 0.55rem; border:1px solid transparent; border-radius:0.4rem; color:#42543a; font-size:0.95rem; transition:background 140ms ease,border-color 140ms ease,transform 140ms ease; }
.shape-choice:hover { transform:translateY(-1px); background:#edf3e7; }
.shape-choice.selected { border-color:#84a773; background:#e6f0df; color:#244b36; box-shadow:inset 0 0 0 1px #84a773; }
.shape-choice:focus-visible { outline:2px solid #3f8061; outline-offset:2px; }
.shape-swatch { display:block; width:1.65rem; height:1rem; border:2px solid #5c8062; background:#fff; }
.shape-swatch.shape-rounded { border-radius:0.3rem; }
.shape-swatch.shape-pill { border-radius:999px; }
.shape-swatch.shape-diamond { width:0.85rem; height:0.85rem; margin:0 0.4rem; transform:rotate(45deg); border-radius:0.1rem; background:#edf4e7; }
.shape-swatch.shape-hexagon { clip-path:polygon(18% 0,82% 0,100% 50%,82% 100%,18% 100%,0 50%); background:#f7f9f1; }
.shape-swatch.shape-document { position:relative; clip-path:polygon(0 0,72% 0,100% 35%,100% 100%,0 100%); border-radius:0.1rem; background:linear-gradient(135deg,#fff 0 69%,#dce9d4 70%); }
.drag-indicator { position:fixed; z-index:60; pointer-events:none; padding:0.65rem 1rem; border-radius:0.5rem; background:#2d5839; color:white; box-shadow:0 6px 24px #25442a35; font-size:1rem; }
.node-sort-move { transition:transform 220ms ease; }
@media(max-width:520px) { .diagram-node { padding-left:2.9rem; } .node-drag-handle { width:1.9rem; left:0.35rem; } }
</style>
