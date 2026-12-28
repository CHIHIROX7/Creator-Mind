<script setup lang="ts">
import { useId } from 'vue'

type Status = 'verified' | 'partial' | 'not_verified'
interface Evidence {
  evidence_id: string
  source_id: string
  chunk_id: string
  title: string
  source_url?: string | null
  excerpt: string
  page_number?: number | null
  section?: string | null
  start_offset: number
  end_offset: number
  origin?: 'document' | 'image_analysis'
}
interface Note {
  claim?: string
  status: Status
  evidence_ids?: string[]
  message: string
}

defineProps<{ sources: Evidence[]; verification?: { status: Status; verification_notes: Note[] } }>()
const prefix = useId()
const labels = { verified: '有证据支持', partial: '部分支持或存疑', not_verified: '当前资料无法核实' }
const colors = { verified: 'text-emerald-800', partial: 'text-amber-800', not_verified: 'text-slate-600' }
</script>

<template>
  <section class="space-y-4 text-sm leading-6" aria-label="资料与核查">
    <div v-if="verification" class="space-y-2">
      <h3 class="font-semibold">重点表述核查 · {{ labels[verification.status] }}</h3>
      <p class="text-slate-500">最多检查 10 条表述，仅比对当前资料，请人工复核。</p>
      <p v-if="!verification.verification_notes.length">未提取到可核查的表述。</p>
      <article v-for="(note, i) in verification.verification_notes" :key="i" class="rounded border p-3">
        <strong :class="colors[note.status]">{{ labels[note.status] }}</strong>
        <p v-if="note.claim">{{ note.claim }}</p>
        <p class="text-slate-600">{{ note.message }}</p>
        <a v-for="id in note.evidence_ids" :key="id" :href="`#${prefix}-${id}`"
           class="mr-2 text-blue-700 underline">查看证据 {{ id }}</a>
      </article>
    </div>
    <h3 class="font-semibold">资料来源（{{ sources.length }} 条片段）</h3>
    <p v-if="!sources.length">未找到相关资料，请补充素材或调整主题。</p>
    <article v-for="item in sources" :id="`${prefix}-${item.evidence_id}`" :key="item.chunk_id"
             tabindex="-1" class="scroll-mt-4 rounded border p-3 target:border-blue-500">
      <strong>{{ item.evidence_id }} · {{ item.title }}</strong>
      <a v-if="item.source_url" :href="item.source_url" target="_blank" rel="noopener noreferrer" class="ml-2 text-blue-700 underline">查看原网页 ↗</a>
      <span v-if="item.page_number != null"> · 第 {{ item.page_number }} 页</span>
      <span v-if="item.section"> · {{ item.section }}</span>
      <p v-if="item.origin === 'image_analysis'" class="text-amber-800">图片自动解析，请核对原图</p>
      <blockquote class="my-2 whitespace-pre-wrap break-words">{{ item.excerpt }}</blockquote>
      <details class="break-all text-xs text-slate-500">
        <summary class="cursor-pointer">原文定位 · 字符 {{ item.start_offset }}–{{ item.end_offset }}</summary>
        <p>{{ item.title }}，字符位置 {{ item.start_offset }}–{{ item.end_offset }}</p>
      </details>
    </article>
  </section>
</template>
