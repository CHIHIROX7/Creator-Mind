<script setup lang="ts">
import StarterKit from '@tiptap/starter-kit'
import { EditorContent, useEditor } from '@tiptap/vue-3'
import { onBeforeUnmount, ref } from 'vue'
import { ApiError, request } from '@/api/client'
import { useAuthStore } from '@/stores/auth'
import { useDraftsStore } from '@/stores/drafts'

const auth = useAuthStore()
const drafts = useDraftsStore()
const userId = auth.user!.id
const pageEpoch = auth.authEpoch
const recovered = drafts.takeCreation(userId)
const title = ref(recovered?.title ?? '知识创作者如何建立可信的 AI 工作流')

const editor = useEditor({
  extensions: [StarterKit],
  content: recovered?.content ?? '',
  editorProps: {
    attributes: {
      class: 'focus:outline-none',
    },
  },
})

interface Draft {
  draft: string
  sources: { number: number; title: string; chunk_id: string; excerpt: string }[]
}

const format = ref('科普文章')
const audience = ref('普通读者')
const length = ref(800)
const useSources = ref(false)
const busy = ref(false)
const error = ref('')
const preview = ref<Draft>()
const applied = ref<Draft>()
const controller = new AbortController()

async function generate() {
  if (busy.value) return
  busy.value = true
  error.value = ''
  try {
    const result = await request<Draft>('/writer/draft', {
      method: 'POST', signal: controller.signal,
      body: JSON.stringify({
        topic: title.value.trim(), format: format.value, audience: audience.value,
        length: length.value, use_sources: useSources.value,
      }),
    }, { private: true })
    if (!controller.signal.aborted) preview.value = result
  } catch (err) {
    if (!controller.signal.aborted) error.value = err instanceof ApiError ? err.message : '生成失败，请检查后端连接。'
  } finally {
    busy.value = false
  }
}

function applyDraft() {
  if (!preview.value || !editor.value) return
  const paragraphs = preview.value.draft.split(/\r?\n/).filter(line => line.trim())
  editor.value.commands.setContent({
    type: 'doc',
    content: paragraphs.map(text => ({ type: 'paragraph', content: [{ type: 'text', text }] })),
  })
  applied.value = preview.value
  preview.value = undefined
}

function toggleBold() {
  editor.value?.chain().focus().toggleBold().run()
}

function toggleItalic() {
  editor.value?.chain().focus().toggleItalic().run()
}

function toggleHeading() {
  editor.value?.chain().focus().toggleHeading({ level: 2 }).run()
}

function toggleBulletList() {
  editor.value?.chain().focus().toggleBulletList().run()
}

function undo() {
  editor.value?.chain().focus().undo().run()
}

function redo() {
  editor.value?.chain().focus().redo().run()
}

const unsubscribe = auth.onPrivateReset((reason) => {
  if (auth.authEpoch !== pageEpoch) return
  if (reason !== 'logout' && editor.value) drafts.saveCreation(userId, title.value, editor.value.getJSON())
  controller.abort()
  preview.value = applied.value = undefined
  audience.value = format.value = error.value = ''
  title.value = ''
  editor.value?.commands.clearContent()
})

onBeforeUnmount(() => {
  controller.abort()
  unsubscribe()
  editor.value?.destroy()
})
</script>

<template>
  <div class="space-y-5">
    <div class="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
      <div>
        <p class="text-[11px] font-semibold uppercase tracking-[0.18em] text-brand-600">Creation studio</p>
        <h2 class="mt-1 text-2xl font-semibold text-ink-950">多 Agent 创作</h2>
        <p class="mt-2 text-sm text-ink-500">输入标题作为写作主题，生成后可预览和编辑。草稿仅在内存中，刷新或主动退出会清除。</p>
        <p v-if="recovered" role="status" class="mt-2 text-sm text-brand-600">已恢复同账号的文章标题与正文；未恢复编辑器撤销历史。</p>
      </div>

    </div>

    <div class="grid gap-6 xl:grid-cols-[minmax(0,1fr)_340px]">
      <section class="panel overflow-hidden">
        <div class="border-b border-ink-100 px-5 py-4">
          <label for="article-title" class="text-[11px] font-medium uppercase tracking-wider text-ink-400">文章标题</label>
          <input
            id="article-title"
            v-model="title" maxlength="1000"
            class="mt-1 w-full border-0 bg-transparent p-0 text-lg font-semibold text-ink-950 placeholder:text-ink-300"
            placeholder="输入创作主题"
          />
        </div>

        <div class="flex flex-wrap items-center gap-1 border-b border-ink-100 bg-ink-50/70 px-3 py-2">
          <button type="button" class="rounded-lg px-2.5 py-1.5 text-xs font-semibold text-ink-600 hover:bg-white hover:shadow-sm" title="撤销" @click="undo">↶</button>
          <button type="button" class="rounded-lg px-2.5 py-1.5 text-xs font-semibold text-ink-600 hover:bg-white hover:shadow-sm" title="重做" @click="redo">↷</button>
          <span class="mx-1 h-5 w-px bg-ink-200"></span>
          <button type="button" class="rounded-lg px-2.5 py-1.5 text-xs font-bold text-ink-700 hover:bg-white hover:shadow-sm" title="加粗" @click="toggleBold">B</button>
          <button type="button" class="rounded-lg px-2.5 py-1.5 text-xs italic text-ink-700 hover:bg-white hover:shadow-sm" title="斜体" @click="toggleItalic">I</button>
          <button type="button" class="rounded-lg px-2.5 py-1.5 text-xs font-semibold text-ink-700 hover:bg-white hover:shadow-sm" title="二级标题" @click="toggleHeading">H2</button>
          <button type="button" class="rounded-lg px-2.5 py-1.5 text-xs font-semibold text-ink-700 hover:bg-white hover:shadow-sm" title="无序列表" @click="toggleBulletList">• 列表</button>
          <span class="ml-auto rounded-full bg-white px-2.5 py-1 text-[10px] text-ink-400 shadow-sm">Tiptap 编辑器已启用</span>
        </div>

        <EditorContent :editor="editor" />
      </section>

      <aside class="space-y-5">
        <form class="panel space-y-4 p-5 text-sm text-ink-600" @submit.prevent="generate">
          <h3 class="panel-heading">Writer · 内容撰写</h3>
          <label class="block">文章体裁<input v-model="format" maxlength="100" class="mt-1 w-full rounded-lg border p-2" /></label>
          <label class="block">目标读者<input v-model="audience" maxlength="100" class="mt-1 w-full rounded-lg border p-2" /></label>
          <label class="block">目标字数<input v-model.number="length" type="number" required min="1" max="5000" class="mt-1 w-full rounded-lg border p-2" /></label>
          <label class="block"><input v-model="useSources" type="checkbox" /> 按标题关键词检索事实素材</label>
          <p class="text-xs leading-5 text-ink-500">写作要求和勾选后匹配的素材摘录将发送至配置的模型服务。无匹配时生成无引用草稿。</p>
          <button class="btn-primary w-full" :disabled="busy || title.trim().length < 2 || title.trim().length > 1000">
            {{ busy ? '正在生成…' : '生成草稿' }}
          </button>
          <p v-if="error" role="alert" class="text-sm text-red-700">{{ error }}</p>
        </form>

        <section v-if="preview || applied" class="panel space-y-3 p-5 text-sm">
          <h3 class="panel-heading">{{ preview ? '草稿预览' : '上次采用的草稿' }} · 未核查</h3>
          <template v-if="preview">
            <p class="max-h-80 overflow-auto whitespace-pre-wrap break-words leading-6">{{ preview.draft }}</p>
            <button class="btn-primary" :disabled="busy" @click="applyDraft">采用并替换正文</button>
            <button class="btn-secondary ml-2" :disabled="busy" @click="preview = undefined">放弃</button>
          </template>
          <p class="text-xs text-ink-500">参考资料 · {{ (preview ?? applied)?.sources.length }} 条</p>
          <details v-for="s in (preview ?? applied)?.sources" :key="s.chunk_id" class="break-words">
            <summary class="cursor-pointer text-brand-600">[{{ s.number }}] {{ s.title }}</summary>
            <p class="mt-2 text-xs leading-5">{{ s.excerpt }}</p>
          </details>
        </section>

        <section class="rounded-2xl border border-amber-200 bg-amber-50/70 p-5">
          <p class="text-xs font-semibold text-amber-800">人工审核提醒</p>
          <p class="mt-2 text-[11px] leading-5 text-amber-700/80">
            AI 草稿不构成事实保证。发布前请核查关键主张、引用和敏感表述。
          </p>
        </section>
      </aside>
    </div>
  </div>
</template>
