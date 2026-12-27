<script setup lang="ts">
import StarterKit from '@tiptap/starter-kit'
import { EditorContent, useEditor } from '@tiptap/vue-3'
import { onBeforeUnmount, onMounted, ref } from 'vue'
import { ApiError, api, request, type Source } from '@/api/client'
import ResearchResults from '@/components/ResearchResults.vue'
import CreationJobs from '@/components/CreationJobs.vue'
import ArticleAssistant from '@/components/ArticleAssistant.vue'
import { useAuthStore } from '@/stores/auth'
import { useDraftsStore } from '@/stores/drafts'
import { worksApi } from '@/api/works'

const auth = useAuthStore()
const drafts = useDraftsStore()
const userId = auth.user!.id
const pageEpoch = auth.authEpoch
const recovered = drafts.takeCreation(userId)
const title = ref(recovered?.title ?? '')
const workId = ref(recovered?.workId)
const saving = ref(false)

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
  status: 'completed' | 'failed'
  current_step: string
  draft: string | null
  sources: InstanceType<typeof ResearchResults>['$props']['sources']
  verification: InstanceType<typeof ResearchResults>['$props']['verification']
  error_message?: string | null
}

const format = ref('科普文章')
const audience = ref('普通读者')
const length = ref(800)
const mode = ref('keyword')
const sourceId = ref('none')
const materials = ref<Source[]>([])
const materialsLoading = ref(false)
const materialsError = ref('')
const busy = ref(false)
const error = ref('')
const applied = ref<Draft>()
const controller = new AbortController()
const exportMessage = ref('')
const topicIdeas = ['给小学生解释彩虹的形成', '如何养成每天阅读的习惯', '人工智能如何帮助知识创作者']

function userMessage(message: string) {
  return /API_KEY|后端|模型密钥|余额不足|模型配置/.test(message)
    ? '写作服务暂时不可用，请稍后重试或联系维护人员。'
    : message
}

async function loadMaterials() {
  if (materialsLoading.value || controller.signal.aborted) return
  materialsLoading.value = true
  materialsError.value = ''
  try {
    const rows: Source[] = []
    let page: Source[]
    do {
      page = await api.listSources(100, rows.length)
      if (controller.signal.aborted) return
      rows.push(...page)
    } while (page.length === 100)
    materials.value = rows.filter(item => item.kind === 'fact' && item.status === 'ready')
    if (sourceId.value && sourceId.value !== 'none' && !materials.value.some(item => item.id === sourceId.value)) sourceId.value = 'none'
  } catch (err) {
    if (!controller.signal.aborted) materialsError.value = err instanceof Error ? err.message : '素材列表读取失败'
  } finally {
    materialsLoading.value = false
  }
}

const jobs = ref<InstanceType<typeof CreationJobs>>()
let previous: { body: string; key: string } | undefined

async function importJob(id: string) {
  if (busy.value || controller.signal.aborted) return
  busy.value = true
  error.value = ''
  try {
    const result = await request<Draft & { topic: string }>('/workflow/jobs/' + id,
      { signal: controller.signal }, { private: true })
    if (controller.signal.aborted || !result.draft) return
    if (editor.value?.getText().trim() && !window.confirm('替换当前正文并作为新草稿打开？')) return
    workId.value = undefined
    title.value = result.topic
    applyDraft(result)
    if (result.error_message) error.value = userMessage(result.error_message)
  } catch (e) {
    if (!controller.signal.aborted) error.value = e instanceof Error ? e.message : '导入失败'
  } finally { busy.value = false }
}

async function generate() {
  if (busy.value || controller.signal.aborted) return
  if (editor.value?.getText().trim() && !window.confirm('保留当前正文，另建一个创作任务？')) return
  busy.value = true
  error.value = ''
  exportMessage.value = ''
  try {
    const body = JSON.stringify({
      topic: title.value.trim(), format: format.value, audience: audience.value,
      length: length.value, use_sources: sourceId.value !== 'none',
      mode: mode.value, source_ids: sourceId.value && sourceId.value !== 'none' ? [sourceId.value] : null,
    })
    if (previous?.body !== body) previous = { body, key: crypto.randomUUID() }
    const result = await request<Omit<Draft, 'status'> & { id: string; status: Draft['status'] | 'queued' | 'running' }>('/workflow/jobs', {
      method: 'POST', signal: controller.signal, body, headers: { 'Idempotency-Key': previous.key },
    }, { private: true })
    previous = undefined
    if (!controller.signal.aborted) {
      if (result.id) void jobs.value?.refresh(0)
      if (result.draft && editor.value?.isEmpty && (result.status === 'completed' || result.status === 'failed')) {
        workId.value = undefined
        applyDraft({ ...result, status: result.status })
      }
      if (result.status === 'failed') error.value = userMessage(result.error_message || '生成失败，请重试。')
    }
  } catch (err) {
    if (!controller.signal.aborted) error.value = err instanceof ApiError ? userMessage(err.message) : '暂时无法连接写作服务，请稍后重试。'
  } finally {
    busy.value = false
  }
}

function applyDraft(result: Draft) {
  if (!result.draft || !editor.value) return
  const paragraphs = result.draft.split(/\r?\n/).filter(line => line.trim())
  editor.value.commands.setContent({
    type: 'doc',
    content: paragraphs.map(text => ({ type: 'paragraph', content: [{ type: 'text', text }] })),
  })
  applied.value = result
}

async function copyArticle() {
  if (!editor.value?.getText().trim()) return
  try {
    await navigator.clipboard.writeText(editor.value.getText())
    if (!controller.signal.aborted) exportMessage.value = '正文已复制'
  } catch {
    if (!controller.signal.aborted) exportMessage.value = '复制失败，请选中正文后手动复制。'
  }
}

async function saveWork() {
  const content = editor.value?.getText().trim()
  if (!content || saving.value || controller.signal.aborted) return
  saving.value = true
  error.value = ''
  try {
    const work = workId.value
      ? await worksApi.update(workId.value, title.value.trim() || '未命名文章', content)
      : await worksApi.create(title.value.trim() || '未命名文章', content)
    workId.value = work.id
    exportMessage.value = '已保存到我的作品'
  } catch (err) {
    if (!controller.signal.aborted) error.value = err instanceof Error ? err.message : '保存失败，请重试。'
  } finally { saving.value = false }
}

function downloadArticle() {
  if (!editor.value?.getText().trim()) return
  const blob = new Blob([title.value + '\n\n' + editor.value.getText()], { type: 'text/plain;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = (title.value.trim().replace(/[\\/:*?"<>|\x00-\x1f]/g, '_').slice(0, 80) || '文章') + '.txt'
  link.click()
  URL.revokeObjectURL(url)
  exportMessage.value = '文章已下载'
}

onMounted(loadMaterials)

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
  applied.value = undefined
  exportMessage.value = ''
  materials.value = []
  sourceId.value = materialsError.value = ''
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
  <div class="space-y-6">
    <div>
      <h2 class="text-2xl font-semibold tracking-tight text-ink-950">今天，想写点什么？</h2>
      <p class="mt-2 text-sm text-ink-500">用你的素材完成写作，并核对关键表述的依据。</p>
      <p v-if="recovered" role="status" class="mt-3 text-sm text-brand-700">已恢复上次登录时保留的草稿。</p>
    </div>

    <CreationJobs ref="jobs" :signal="controller.signal" @select="importJob" />
    <div class="grid items-start gap-6 xl:grid-cols-[320px_minmax(0,1fr)]">
      <form class="panel min-w-0 space-y-5 p-5 sm:p-6" @submit.prevent="generate">
        <h3 class="text-base font-semibold text-ink-950">开始写作</h3>
        <label for="article-title" class="block text-sm font-medium text-ink-700">创作主题
          <textarea id="article-title" v-model="title" rows="3" required minlength="2" maxlength="1000"
                    class="field mt-2 resize-y" placeholder="例如：青禾图书馆的开放与阅读活动"></textarea>
        </label>
        <details class="rounded-xl border border-ink-100 p-3">
          <summary class="cursor-pointer text-sm text-ink-600">调整体裁、读者和字数</summary>
          <div class="mt-4 space-y-4">
            <label class="block text-sm text-ink-700">文章体裁<input v-model="format" maxlength="100" class="field mt-2" /></label>
            <label class="block text-sm text-ink-700">目标读者<input v-model="audience" maxlength="100" class="field mt-2" /></label>
            <label class="block text-sm text-ink-700">目标字数<input v-model.number="length" type="number" required min="1" max="5000" class="field mt-2" /></label>
          </div>
        </details>
        <label class="block text-sm text-ink-700">参考素材
          <select v-model="sourceId" aria-label="素材范围" :disabled="busy || materialsLoading" class="field mt-2">
            <option value="none">不使用素材，直接写作</option>
            <option value="">从全部可用素材中查找</option>
            <option v-for="item in materials" :key="item.id" :value="item.id">{{ item.title }}</option>
          </select>
        </label>
        <label v-if="sourceId !== 'none'" class="block text-sm text-ink-700">查找方式
          <select v-model="mode" aria-label="检索方式" :disabled="busy" class="field mt-2">
            <option value="keyword">按关键词查找</option>
            <option value="semantic">按语义查找</option>
          </select>
        </label>
        <p v-if="materialsLoading" role="status" class="text-xs text-ink-500">正在读取素材…</p>
        <p v-if="materialsError" role="alert" class="text-xs text-rose-700">素材暂时无法读取，可直接写作。
          <button type="button" class="underline" @click="loadMaterials">重新读取</button>
        </p>
        <button type="submit" class="btn-primary w-full" :disabled="busy || title.trim().length < 2 || title.trim().length > 1000">
          {{ busy ? '正在生成文章…' : '生成文章' }}
        </button>
        <p v-if="error" role="alert" class="rounded-xl bg-rose-50 p-3 text-sm leading-6 text-rose-700">{{ error }}</p>
        <p class="text-xs leading-5 text-ink-400">主题和选中的素材摘录将用于 AI 生成。</p>
        <div v-if="!title.trim()" class="space-y-2 border-t border-ink-100 pt-4">
          <p class="text-xs text-ink-500">试试这些主题</p>
          <button v-for="idea in topicIdeas" :key="idea" type="button" class="block w-full rounded-lg px-2 py-2 text-left text-xs leading-5 text-brand-700 hover:bg-brand-50" @click="title = idea">{{ idea }} →</button>
        </div>
      </form>

      <div class="min-w-0 space-y-5">
        <section class="panel min-w-0 overflow-hidden" aria-label="文章正文">
          <div class="flex flex-wrap items-center justify-between gap-2 border-b border-ink-100 px-5 py-4 sm:px-6">
            <h3 class="text-base font-semibold text-ink-950">文章正文</h3>
            <div class="flex flex-wrap gap-2">
              <button type="button" class="btn-primary px-3 py-2 text-xs" :disabled="!editor || editor.isEmpty || busy || saving" @click="saveWork">{{ saving ? '正在保存…' : workId ? '保存修改' : '保存到作品' }}</button>
              <button type="button" class="btn-secondary px-3 py-2 text-xs" :disabled="!editor || editor.isEmpty || busy" @click="copyArticle">复制正文</button>
              <button type="button" class="btn-secondary px-3 py-2 text-xs" :disabled="!editor || editor.isEmpty || busy" @click="downloadArticle">下载文章</button>
            </div>
          </div>
          <div class="flex flex-wrap items-center gap-1 border-b border-ink-100 bg-ink-50/50 px-4 py-2">
            <button type="button" class="editor-tool" title="撤销" @click="undo">↶</button>
            <button type="button" class="editor-tool" title="重做" @click="redo">↷</button>
            <span class="mx-2 h-4 w-px bg-ink-200"></span>
            <button type="button" class="editor-tool font-bold" title="加粗" @click="toggleBold">B</button>
            <button type="button" class="editor-tool italic" title="斜体" @click="toggleItalic">I</button>
            <button type="button" class="editor-tool" title="二级标题" @click="toggleHeading">H2</button>
            <button type="button" class="editor-tool" title="无序列表" @click="toggleBulletList">列表</button>
          </div>
          <div class="manuscript-editor relative">
            <p v-if="editor?.isEmpty" class="pointer-events-none absolute left-6 right-6 top-6 text-sm leading-6 text-ink-400">输入创作主题，生成你的第一篇文章；也可以在这里直接写作。</p>
            <EditorContent :editor="editor" />
          </div>
          <p class="border-t border-ink-100 px-5 py-3 text-xs leading-5 text-ink-500 sm:px-6">正文仅保留在当前页面，请及时复制保存。刷新或退出后会清除。</p>
        </section>
        <p v-if="exportMessage" role="status" class="px-1 text-sm text-brand-700">{{ exportMessage }}</p>
        <section v-if="applied" class="panel p-5 sm:p-6" aria-label="生成结果">
          <details open>
            <summary class="cursor-pointer text-sm font-medium text-brand-800">文章依据与核查结果</summary>
            <p class="my-4 text-xs leading-5 text-ink-500">以下核查针对生成时的草稿快照，编辑后的正文需重新核查。</p>
            <ResearchResults :sources="applied.sources" :verification="applied.verification" />
          </details>
        </section>
        <ArticleAssistant :editor="editor" :generating="busy" @title="title = $event" />
        <p class="px-1 text-xs leading-6 text-ink-500">发布前请人工核对关键事实和引用，核查结果仅作为辅助。</p>
      </div>
    </div>
  </div>
</template>

<style scoped>
.field {
  @apply block w-full min-w-0 rounded-xl border border-ink-200 bg-white px-3 py-2.5 text-sm text-ink-800 transition placeholder:text-ink-400 focus:border-brand-400;
}
.editor-tool {
  @apply grid min-h-9 min-w-9 place-items-center rounded-lg px-2 text-xs text-ink-600 transition hover:bg-white hover:text-ink-950;
}
.manuscript-editor :deep(.tiptap) {
  min-height: 340px;
  padding: 1.5rem;
  overflow-wrap: anywhere;
}
@media (max-width: 640px) {
  .manuscript-editor :deep(.tiptap) { min-height: 220px; }
}
</style>
