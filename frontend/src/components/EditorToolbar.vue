<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import type { Editor } from '@tiptap/vue-3'
import { fontFamilies, fontSizes } from '@/utils/editorTypography'

const props = defineProps<{ editor?: Editor }>()
const revision = ref(0)
watch(() => props.editor, (editor, _, onCleanup) => {
  const update = () => revision.value++
  editor?.on('transaction', update)
  onCleanup(() => editor?.off('transaction', update))
}, { immediate: true })
const heading = computed(() => {
  void revision.value
  for (const level of [1, 2, 3]) if (props.editor?.isActive('heading', { level })) return String(level)
  return 'paragraph'
})
function changeHeading(event: Event) {
  const value = (event.target as HTMLSelectElement).value
  if (value === 'paragraph') props.editor?.chain().focus().setParagraph().run()
  else props.editor?.chain().focus().setHeading({ level: Number(value) as 1 | 2 | 3 }).run()
}
const typography = computed(() => { void revision.value; return props.editor?.getAttributes('textStyle') || {} })
function setStyle(attribute: string, event: Event) {
  const value = (event.target as HTMLInputElement).value || null
  props.editor?.chain().focus().setMark('textStyle', { [attribute]: value }).run()
}
const groups = [
  [
    { label: '撤销', key: 'undo', run: (e: Editor) => e.chain().focus().undo().run() },
    { label: '重做', key: 'redo', run: (e: Editor) => e.chain().focus().redo().run() },
  ],
  [
    { label: '加粗', key: 'bold', run: (e: Editor) => e.chain().focus().toggleBold().run() },
    { label: '斜体', key: 'italic', run: (e: Editor) => e.chain().focus().toggleItalic().run() },
    { label: '下划线', key: 'underline', run: (e: Editor) => e.chain().focus().toggleMark('underline').run() },
    { label: '删除线', key: 'strike', run: (e: Editor) => e.chain().focus().toggleStrike().run() },
    { label: '行内代码', key: 'code', run: (e: Editor) => e.chain().focus().toggleCode().run() },
  ],
  [
    { label: '无序列表', key: 'bulletList', run: (e: Editor) => e.chain().focus().toggleBulletList().run() },
    { label: '有序列表', key: 'orderedList', run: (e: Editor) => e.chain().focus().toggleOrderedList().run() },
    { label: '引用', key: 'blockquote', run: (e: Editor) => e.chain().focus().toggleBlockquote().run() },
    { label: '代码块', key: 'codeBlock', run: (e: Editor) => e.chain().focus().toggleCodeBlock().run() },
    { label: '分隔线', key: 'horizontalRule', run: (e: Editor) => e.chain().focus().setHorizontalRule().run() },
    { label: '清除格式', key: 'clear', run: (e: Editor) => e.chain().focus().unsetAllMarks().clearNodes().run() },
  ],
]
const tools = computed(() => {
  void revision.value
  return groups.map(group => group.map(tool => ({
    ...tool,
    active: props.editor?.isActive(tool.key) ?? false,
    disabled: !props.editor || (tool.key === 'undo' && !props.editor.can().undo()) || (tool.key === 'redo' && !props.editor.can().redo()),
  })))
})
const statistics = computed(() => {
  void revision.value
  const text = props.editor?.getText() || ''
  const selected = props.editor ? props.editor.state.doc.textBetween(props.editor.state.selection.from, props.editor.state.selection.to, ' ') : ''
  return { count: Array.from(text.replace(/\s/g, '')).length, selected: Array.from(selected.replace(/\s/g, '')).length }
})
</script>

<template>
  <div class="writing-tools" role="group" aria-label="正文排版工具">
    <label class="paragraph-select">段落
      <select aria-label="段落样式" :value="heading" :disabled="!editor" @change="changeHeading">
        <option value="paragraph">正文</option><option value="1">一级标题</option><option value="2">二级标题</option><option value="3">三级标题</option>
      </select>
    </label>
    <div class="typography-controls tool-group">
      <span class="tool-group-label">字体样式 · 选中文字后设置，也可先设置再输入</span>
      <label>字体<select aria-label="字体" :value="typography.fontFamily || ''" :disabled="!editor" @change="setStyle('fontFamily', $event)"><option v-for="font in fontFamilies" :key="font.value" :value="font.value">{{ font.label }}</option></select></label>
      <label>字号<select aria-label="字号" :value="typography.fontSize || ''" :disabled="!editor" @change="setStyle('fontSize', $event)"><option value="">默认</option><option v-for="size in fontSizes" :key="size" :value="size + 'px'">{{ size }} px</option></select></label>
      <label>文字颜色<input type="color" aria-label="文字颜色" :value="typography.color || '#353a45'" :disabled="!editor" @input="setStyle('color', $event)" /></label>
      <label>高亮<input type="color" aria-label="文字高亮" :value="typography.backgroundColor || '#fff1a8'" :disabled="!editor" @input="setStyle('backgroundColor', $event)" /></label>
      <button type="button" :disabled="!editor" @mousedown.prevent @click="editor?.chain().focus().setMark('textStyle', { backgroundColor: null }).run()">取消高亮</button>
    </div>
    <div v-for="(group, index) in tools" :key="index" class="tool-group">
      <span class="tool-group-label">{{ ['历史', '文字', '结构'][index] }}</span>
      <button v-for="tool in group" :key="tool.key" type="button" :aria-label="tool.label"
              :aria-pressed="['undo', 'redo', 'clear', 'horizontalRule'].includes(tool.key) ? undefined : tool.active"
              :disabled="tool.disabled" :class="{ 'is-active': tool.active }" :title="tool.label"
              @mousedown.prevent @click="editor && tool.run(editor)"><span v-if="tool.key === 'bold'" class="tool-letter font-bold" aria-hidden="true">B</span><span v-else-if="tool.key === 'italic'" class="tool-letter italic" aria-hidden="true">I</span>{{ tool.label }}</button>
    </div>
    <p class="writing-count">{{ statistics.count }} 字（不含空白）<span v-if="statistics.selected"> · 已选 {{ statistics.selected }} 字</span></p>
  </div>
</template>

<style scoped>
.typography-controls { flex-basis:100%; }
.typography-controls label { display:flex; align-items:center; gap:0.5rem; margin:0.2rem 0.6rem 0.2rem 0; color:#52694a; font-size:1.0625rem; }
.typography-controls select { min-height:2.75rem; max-width:100%; padding:0.35rem 0.6rem; border:1px solid #c8d7bf; border-radius:0.4rem; background:white; font-size:1.0625rem; }
.typography-controls input[type=color] { width:2.8rem; height:2.75rem; padding:0.25rem; background:white; border:1px solid #c8d7bf; border-radius:0.4rem; cursor:pointer; }
.writing-tools { display: flex; flex-wrap: wrap; align-items: center; gap: 0.65rem; padding: 0.85rem 1rem; border-bottom: 1px solid #d9e2de; background: #f5f8f6; }
.paragraph-select { display: flex; flex-wrap: wrap; align-items: center; gap: 0.5rem; color: #56665e; font-size: 1.0625rem; }
.paragraph-select select { max-width: 100%; min-height: 2.75rem; padding: 0.35rem 0.5rem; border: 1px solid #c8d7cf; border-radius: 0.45rem; background: white; color: #183f38; font-size: 1.0625rem; }
.tool-group { display: flex; align-items:center; flex-wrap: wrap; gap: 0.25rem; padding-left: 0.65rem; border-left: 1px solid #cedcd4; }
.tool-group button { min-height: 2.75rem; padding: 0.35rem 0.6rem; border: 1px solid transparent; border-radius: 0.4rem; color: #44594e; font-size: 1.0625rem; transition: background-color 150ms ease; }
.tool-group button:hover:not(:disabled) { background: white; border-color: #c8d7cf; }
.tool-group button.is-active { background: #d6efe8; border-color: #82b9a5; color: #183f38; }
.tool-group button:disabled { opacity: 0.4; cursor: not-allowed; }
.writing-count { flex-basis: 100%; margin: 0; padding-top: 0.3rem; color: #65766c; font-size: 1rem; }
@media (max-width: 640px) { .tool-group { border-left: 0; padding-left: 0; } }

.tool-group-label { width:100%; margin:0 0 0.3rem; color:#86967b; font-size:1rem; }
.tool-group { flex:1 1 auto; border-left:0; padding:0.6rem; border:1px solid #dce5d5; border-radius:0.6rem; background:#fcfdfb; }
.tool-group button { display:inline-flex; align-items:center; gap:0.4rem; border-color:#e1e7dc; background:white; }
.tool-letter { font-family:Georgia,serif; color:#42613b; }
.writing-tools { align-items:stretch; background:#f6f8f2; }
.paragraph-select { align-self:center; padding:0.5rem; }
.writing-count { border-top:1px solid #dce5d5; padding-top:0.65rem; }
</style>
