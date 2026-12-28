<script setup lang="ts">
import type { Diagram, DiagramNode } from '@/api/diagrams'

const props = defineProps<{ diagram: Diagram }>()

function move(i: number, delta: number) {
  const nodes = props.diagram.nodes
  if (delta === 0 && nodes.length <= 1) return
  const [node] = nodes.splice(i, 1)
  if (delta) nodes.splice(i + delta, 0, node)
  nodes.forEach((item, index) => { item.order = index + 1 })
}

function change(node: DiagramNode) {
  node.status = 'needs_review'
}
</script>

<template>
  <section class="panel space-y-4 p-5">
    <h3 class="panel-heading">编辑图解</h3>
    <label class="block text-sm">图解标题
      <input v-model="diagram.title" maxlength="60" class="mt-1 w-full rounded-lg border p-2" />
    </label>
    <article v-for="(node, i) in diagram.nodes" :key="i" class="space-y-2 border-t pt-4">
      <div class="flex flex-wrap items-center gap-3 text-sm">
        <strong>节点 {{ i + 1 }}</strong>
        <span v-if="node.status === 'needs_review'" class="rounded bg-amber-50 px-2 text-amber-800">待核对</span>
        <button class="ml-auto text-brand-700 disabled:opacity-30" :disabled="i === 0" @click="move(i, -1)">上移</button>
        <button class="text-brand-700 disabled:opacity-30" :disabled="i === diagram.nodes.length - 1" @click="move(i, 1)">下移</button>
        <button class="text-rose-700 disabled:opacity-30" :disabled="diagram.nodes.length === 1" @click="move(i, 0)">删除</button>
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
          <strong class="mb-1 block">{{ e.id }} · {{ diagram.source_title }} · {{ e.location }}</strong>{{ e.excerpt }}
        </blockquote>
      </details>
    </article>
  </section>
</template>
