<script setup lang="ts">
import { onBeforeUnmount, ref, watch } from 'vue'
import type { Editor } from '@tiptap/vue-3'
import { request } from '@/api/client'
import { useAuthStore } from '@/stores/auth'

type PublishResult = { action: 'publish'; titles: string[]; summary: string; social_post: string }
type ReviseResult = { action: 'revise'; revised: string }
type StudyResult = { action: 'study'; cards: { title: string; content: string }[];
  questions: { question: string; options: string[]; answer_index: number; explanation: string }[] }
type Result = PublishResult | ReviseResult | StudyResult
const props = defineProps<{ editor?: Editor; generating: boolean }>()
const emit = defineEmits<{ title: [value: string] }>()
const action = ref<'publish' | 'revise' | 'study'>('publish')
const mode = ref('polish')
const selection = ref('')
const result = ref<Result>()
const busy = ref(false)
const error = ref('')
const message = ref('')
const answers = ref<Record<number, number>>({})
let revision = 0
let resultRevision = -1
let selectionRange = { from: 0, to: 0 }
let resultRange = { from: 0, to: 0 }
const originalSelection = ref('')
const controller = new AbortController()

function readSelection() {
  const editor = props.editor
  if (!editor) return
  const { from, to } = editor.state.selection
  selectionRange = { from, to }
  selection.value = editor.state.doc.textBetween(from, to, '\n\n')
}
function changed() {
  revision++
  result.value = undefined
  originalSelection.value = ''
  message.value = error.value = ''
  readSelection()
}
watch(() => props.editor, (editor, oldEditor) => {
  oldEditor?.off('selectionUpdate', readSelection)
  oldEditor?.off('update', changed)
  editor?.on('selectionUpdate', readSelection)
  editor?.on('update', changed)
  readSelection()
}, { immediate: true })

async function run() {
  const text = props.editor?.getText() || ''
  if (!text.trim() || busy.value || props.generating || controller.signal.aborted) return
  if (text.length > 30000) { error.value = '当前支持处理三万字以内的文章。'; return }
  if (action.value === 'revise' && !selection.value.trim()) { error.value = '请先在正文中选中要修改的文字。'; return }
  const snapshot = revision
  const range = { ...selectionRange }
  const selected = selection.value
  busy.value = true
  error.value = message.value = ''
  result.value = undefined
  try {
    const output = await request<Result>('/article/assist', { method: 'POST', signal: controller.signal,
      body: JSON.stringify({ action: action.value, text, mode: mode.value, selection: selected }),
    }, { private: true })
    if (controller.signal.aborted) return
    if (snapshot !== revision) { error.value = '正文已发生变化，请基于最新内容重新生成。'; return }
    result.value = output
    resultRevision = snapshot
    resultRange = range
    originalSelection.value = selected
    answers.value = {}
  } catch (err) {
    if (!controller.signal.aborted) {
      const text = err instanceof Error ? err.message : '暂时无法生成，请重试。'
      error.value = /API_KEY|后端|模型密钥|余额不足|模型配置/.test(text) ? '写作服务暂时不可用，请稍后重试。' : text
    }
  } finally { busy.value = false }
}

function applyRevision() {
  if (result.value?.action !== 'revise' || resultRevision !== revision || !props.editor) return
  const lines = result.value.revised.split(/\r?\n/).filter(line => line.trim())
  const content = lines.length === 1 ? { type: 'text', text: lines[0] } : lines.map(text => ({
    type: 'paragraph', content: [{ type: 'text', text }],
  }))
  props.editor.chain().focus().insertContentAt(resultRange, content).run()
  message.value = '已替换选中文段，可在编辑器中撤销。'
}
async function copy(text: string) {
  try {
    await navigator.clipboard.writeText(text)
    if (!controller.signal.aborted) message.value = '已复制'
  } catch { if (!controller.signal.aborted) error.value = '复制失败，请手动选择文字复制。' }
}
const unsubscribe = useAuthStore().onPrivateReset(() => { controller.abort(); changed(); selection.value = '' })
onBeforeUnmount(() => {
  controller.abort()
  unsubscribe()
  props.editor?.off('selectionUpdate', readSelection)
  props.editor?.off('update', changed)
})
</script>

<template>
  <section v-if="editor && !editor.isEmpty" class="panel min-w-0 p-5 sm:p-6" aria-label="文章处理面板">
    <h3 class="text-base font-semibold text-ink-950">标题、改写和自测</h3>
    <div class="mt-4 flex flex-wrap gap-3">
      <select v-model="action" aria-label="文章工具" :disabled="busy" class="min-w-0 rounded-xl border border-ink-200 px-3 py-2 text-sm">
        <option value="publish">标题、摘要和发布文案</option>
        <option value="revise">选中文段改写</option>
        <option value="study">知识卡片与自测</option>
      </select>
      <select v-if="action === 'revise'" v-model="mode" aria-label="改写方式" :disabled="busy" class="rounded-xl border border-ink-200 px-3 py-2 text-sm">
        <option value="polish">润色</option><option value="shorten">缩写</option><option value="expand">扩写</option>
      </select>
      <button class="btn-primary text-sm" :disabled="busy || generating || !editor || editor.isEmpty" @click="run">{{ busy ? '正在整理…' : '开始整理' }}</button>
    </div>
    <p v-if="action === 'revise'" class="mt-3 text-xs leading-6 text-ink-500">先在正文中选中文字，生成后可比较并确认替换。</p>
    <p v-else class="mt-3 text-xs leading-6 text-ink-500">基于当前正文生成，结果可复制使用。请先核对原文中的事实。</p>
    <p v-if="error" role="alert" class="mt-3 text-sm text-rose-700">{{ error }}</p>
    <p v-if="message" role="status" class="mt-3 text-sm text-brand-700">{{ message }}</p>
    <div v-if="result" class="mt-5 space-y-4 border-t border-ink-100 pt-5">
      <template v-if="result.action === 'publish'">
        <h4 class="text-sm font-semibold">备选标题</h4>
        <button v-for="item in result.titles" :key="item" class="block w-full rounded-xl bg-brand-50 p-3 text-left text-sm text-brand-800 hover:bg-brand-100" @click="emit('title', item)">{{ item }} <span class="ml-2 text-xs">使用标题</span></button>
        <article class="rounded-xl border border-ink-100 p-4"><h4 class="text-sm font-semibold">文章摘要</h4><p class="my-3 whitespace-pre-wrap text-sm leading-7">{{ result.summary }}</p><button class="text-xs text-brand-700" @click="copy(result.summary)">复制摘要</button></article>
        <article class="rounded-xl border border-ink-100 p-4"><h4 class="text-sm font-semibold">发布文案</h4><p class="my-3 whitespace-pre-wrap text-sm leading-7">{{ result.social_post }}</p><button class="text-xs text-brand-700" @click="copy(result.social_post)">复制文案</button></article>
      </template>
      <template v-else-if="result.action === 'revise'">
        <div class="grid gap-3 sm:grid-cols-2"><article class="rounded-xl bg-ink-50 p-4"><h4 class="text-xs text-ink-500">原文</h4><p class="mt-2 whitespace-pre-wrap text-sm leading-7">{{ originalSelection }}</p></article><article class="rounded-xl bg-brand-50 p-4"><h4 class="text-xs text-brand-700">改写建议</h4><p class="mt-2 whitespace-pre-wrap text-sm leading-7">{{ result.revised }}</p></article></div>
        <button class="btn-primary text-sm" @click="applyRevision">替换选中文段</button>
      </template>
      <template v-else>
        <div class="grid gap-3 sm:grid-cols-2"><article v-for="card in result.cards" :key="card.title" class="rounded-xl bg-brand-50 p-4"><h4 class="text-sm font-semibold text-brand-900">{{ card.title }}</h4><p class="mt-2 whitespace-pre-wrap text-sm leading-7 text-ink-700">{{ card.content }}</p></article></div>
        <h4 class="pt-2 text-sm font-semibold">读完了，试着回答一下</h4>
        <article v-for="(question, index) in result.questions" :key="index" class="space-y-3 rounded-xl border border-ink-200 p-4">
          <p class="text-sm font-medium">{{ question.question }}</p>
          <button v-for="(option, choice) in question.options" :key="choice" class="block w-full rounded-lg border px-3 py-2 text-left text-sm" :class="answers[index] === choice ? 'border-brand-500 bg-brand-50' : 'border-ink-100 hover:bg-ink-50'" :aria-pressed="answers[index] === choice" @click="answers[index] = choice">{{ String.fromCharCode(65 + choice) }}. {{ option }}</button>
          <p v-if="answers[index] !== undefined" class="rounded-lg bg-ink-50 p-3 text-sm leading-7"><strong>{{ answers[index] === question.answer_index ? '回答正确。' : '再对照文章想一想。' }}</strong>参考答案 {{ String.fromCharCode(65 + question.answer_index) }}。{{ question.explanation }}</p>
        </article>
      </template>
    </div>
  </section>
</template>
