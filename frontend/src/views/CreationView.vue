<script setup lang="ts">
import StarterKit from '@tiptap/starter-kit'
import { TextStyle, Underline } from '@/utils/editorTypography'
import { EditorContent, useEditor } from '@tiptap/vue-3'
import { computed, nextTick, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { ApiError, api, request, type Source } from '@/api/client'
import ResearchResults from '@/components/ResearchResults.vue'
import SharedMaterialPicker from '@/components/SharedMaterialPicker.vue'
import CreationJobs from '@/components/CreationJobs.vue'
import ArticleAssistant from '@/components/ArticleAssistant.vue'
import AppIcon from '@/components/AppIcon.vue'
import EditorToolbar from '@/components/EditorToolbar.vue'
import { useAuthStore } from '@/stores/auth'
import { useDraftsStore } from '@/stores/drafts'
import { worksApi, type Work } from '@/api/works'
import SaveWorkDialog from '@/components/SaveWorkDialog.vue'
import DraftStatus from '@/components/DraftStatus.vue'
import { useLocalRecovery } from '@/composables/useLocalRecovery'
import { rememberEditing } from '@/utils/editingHistory'

const auth = useAuthStore()
const route = useRoute()
const drafts = useDraftsStore()
const userId = auth.user!.id
const pageEpoch = auth.authEpoch
const recovered = drafts.takeCreation(userId)
const title = ref(recovered?.title ?? '')
const workId = ref(recovered?.workId)
const saveOpen = ref(false)
const projectId = ref<string | null>(typeof route?.query.projectId === 'string' ? route.query.projectId : null)
const draftReady = ref(false)
const revision = ref(0)
const saving = ref(false)
const focused = ref(false)

const editor = useEditor({
  extensions: [StarterKit, TextStyle, Underline],
  onUpdate: () => { revision.value++ },
  onSelectionUpdate: () => { revision.value++ },
  content: recovered?.content ?? '',
  editorProps: {
    attributes: {
      class: 'focus:outline-none',
    },
  },
})

const showEditorHint = computed(() => {
  revision.value
  const content = editor.value?.getJSON().content
  return !!editor.value?.isEmpty && content?.length === 1 && content[0].type === 'paragraph'
})

const localDraft = useLocalRecovery(`article:${recovered?.workId || route?.query.workId || 'new:' + (route?.query.projectId || '')}`, () => {
  revision.value
  if (!editor.value || (editor.value.isEmpty && !title.value.trim())) return null
  rememberEditing(userId, workId.value, editor.value.state.selection.from, `正文第 ${editor.value.state.doc.resolve(editor.value.state.selection.from).index(0) + 1} 段`)
  return { title: title.value, content: editor.value.getJSON(), workId: workId.value, projectId: projectId.value, cursor: editor.value.state.selection.from, format: format.value, audience: audience.value, length: length.value, mode: mode.value, sourceId: sourceId.value }
}, async value => {
  if (!value.content || value.content.type !== 'doc' || typeof value.title !== 'string') throw new Error('invalid draft')
  title.value = value.title
  format.value = value.format || format.value
  audience.value = value.audience || audience.value
  length.value = value.length || length.value
  mode.value = value.mode || mode.value
  sourceId.value = value.sourceId || sourceId.value
  workId.value = value.workId
  projectId.value = value.projectId
  editor.value?.commands.setContent(value.content)
  await nextTick()
  editor.value?.commands.setTextSelection(Math.min(Math.max(1, value.cursor || 1), editor.value.state.doc.content.size))
  scrollToEditingPosition()
}, () => draftReady.value)

function scrollToEditingPosition() {
  if (!editor.value) return
  const node = editor.value.view.domAtPos(editor.value.state.selection.from).node
  const element = node instanceof Element ? node : node.parentElement
  element?.closest('p, h1, h2, h3, li')?.scrollIntoView?.({ block: 'center' })
}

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
const sharedCategory = ref('')
const sharedMode = ref<'all' | 'selected' | 'none'>('all')
const selectedSharedIds = ref<string[]>([])
const materials = ref<Source[]>([])
const materialsLoading = ref(false)
const materialsError = ref('')
const busy = ref(false)
const error = ref('')
const applied = ref<Draft>()
const controller = new AbortController()
const exportMessage = ref('')
const topicIdeas = ['给小学生解释彩虹的形成', '如何养成每天阅读的习惯', '城市图书馆怎样吸引年轻读者']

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
      length: length.value, use_sources: sharedMode.value !== 'none',
      mode: mode.value, source_ids: sharedMode.value === 'selected' ? selectedSharedIds.value.filter(id => materials.value.some(item => item.id === id)) : sharedMode.value === 'none' ? [] : null,
      shared_categories: sharedMode.value === 'all' && sharedCategory.value ? [sharedCategory.value] : null,
      shared_material_ids: sharedMode.value === 'selected' ? selectedSharedIds.value.filter(id => !materials.value.some(item => item.id === id)) : null,
      include_shared: sharedMode.value !== 'none',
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

function saveWork() {
  if (editor.value?.getText().trim() && !controller.signal.aborted) saveOpen.value = true
}
function savedWork(work: Work) {
  workId.value = work.id
  title.value = work.title
  projectId.value = work.project_id ?? null
  saveOpen.value = false
  exportMessage.value = '已保存到我的作品'
  localDraft.archived()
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

function paragraphs(text: string) {
  const blocks = text.split(/\n\s*\n/).map(item => item.trim()).filter(Boolean)
  if (blocks.length === 1) {
    const lines = text.split(/\r?\n/).map(item => item.trim()).filter(Boolean)
    if (lines.length > 1) return lines
  }
  return blocks
}

async function openRequestedWork() {
  if (recovered?.workId) {
    try { projectId.value = (await worksApi.get(recovered.workId)).project_id ?? null }
    catch (err) { error.value = err instanceof Error ? err.message : '作品项目读取失败' }
    return
  }
  if (recovered || !route || typeof route.query.workId !== 'string') return
  try {
    const work = await worksApi.get(route.query.workId)
    if (controller.signal.aborted) return
    title.value = work.title
    workId.value = work.id
    projectId.value = work.project_id ?? null
    editor.value?.commands.setContent(work.data && 'doc' in work.data ? work.data.doc : {
      type: 'doc',
      content: paragraphs(work.content).map(text => ({
        type: 'paragraph',
        content: [{ type: 'text', text }],
      })),
    })
    const target = Number(route.query.paragraphIndex)
    if (!Number.isInteger(target) || target < 0) return
    await nextTick()
    const paragraph = editor.value?.view.dom.querySelectorAll('p').item(target)
    if (!paragraph) return
    paragraph.scrollIntoView({ block: 'center', behavior: 'smooth' })
    paragraph.classList.add('guide-focus')
    window.setTimeout(() => paragraph.classList.remove('guide-focus'), 2500)
  } catch (err) {
    if (!controller.signal.aborted) error.value = err instanceof Error ? err.message : '文章暂时无法读取。'
  }
}

onMounted(async () => {
  void loadMaterials()
  await openRequestedWork()
  if (controller.signal.aborted) return
  const cursor = Number(route?.query.cursor)
  if (Number.isInteger(cursor) && cursor > 0 && editor.value) editor.value.commands.setTextSelection(Math.min(cursor, editor.value.state.doc.content.size))
  if (cursor > 0) scrollToEditingPosition()
  draftReady.value = true
})

function downloadFormattedArticle() {
  if (!editor.value || editor.value.isEmpty) return
  const escape = (value: string) => value.replace(/[&<>"']/g, char => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[char]!)
  const heading = escape(title.value.trim() || '未命名文章')
  const html = `<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${heading}</title><style>body{max-width:800px;margin:40px auto;padding:0 24px;font:18px/1.85 sans-serif;color:#222}blockquote{border-left:3px solid #7dcbb7;padding-left:16px}pre{white-space:pre-wrap;background:#f2f4f3;padding:16px}code{overflow-wrap:anywhere}hr{border:0;border-top:1px solid #ccd8d1}
.brief-heading { display:flex; gap:0.85rem; align-items:center; padding-bottom:1.2rem; border-bottom:1px solid #d8e3d4; }
.brief-number { font-family:Georgia,serif; font-size:1.8rem; font-style:italic; color:#71916a; }
.brief-heading p { margin-top:0.25rem; font-size:1rem; color:#788b70; }
.writing-brief { border-color:#cfddc9; background:#fcfdfb; }
.writing-brief .field { border-radius:0.5rem; border-color:#c8d6c3; line-height:1.65; }
.writing-brief textarea.field { min-height:9rem; background:#fff; }
.brief-options { background:#f3f7f0; border-color:#d5e1ce; }
.brief-options summary { color:#527049; }
.manuscript-panel { border-color:#cbd9c5; border-radius:0.8rem; }
.manuscript-header { background:#fff; }
.manuscript-label { margin:0 0 0.25rem; color:#7b8d72; font-size:1rem; }
.manuscript-file-actions button { font-size:1.0625rem; }
.manuscript-editor { padding:clamp(0.75rem,2.5vw,2.5rem); background:#edf2e9; }
.draft-paper { max-width:52rem; margin:0 auto; border:1px solid #dce3d4; border-left:4px solid #d1dcc8; background:white; box-shadow:0 5px 0 #dce5d6,0 10px 25px -18px #29402650; }
.paper-running-head { display:flex; justify-content:space-between; align-items:center; gap:1rem; margin:0 clamp(1rem,3vw,2.5rem); padding:1rem 0; border-bottom:1px solid #e4e9de; color:#829078; font-size:1rem; }
.paper-running-head > span:first-child { overflow:hidden; white-space:nowrap; text-overflow:ellipsis; }
.paper-running-head > span:last-child { flex-shrink:0; }
.manuscript-editor :deep(.tiptap) { min-height:28rem; padding:1.75rem clamp(1rem,3vw,2.5rem); line-height:1.9; }
.paper-placeholder { position:absolute; top:2rem; left:clamp(1rem,3vw,2.5rem); right:1rem; color:#a1af96; pointer-events:none; }
.paper-placeholder > p { margin:1rem 0 0.5rem; font-family:'Songti SC',SimSun,serif; font-size:1.6rem; color:#7f9373; }
.paper-placeholder > span { display:block; max-width:28rem; line-height:1.8; font-size:1.125rem; }
.paper-ending { display:flex; gap:0.65rem; align-items:center; justify-content:center; padding:1.5rem; color:#bccab1; }
.paper-ending > span { width:2rem; height:1px; background:#d8e1d0; }
.manuscript-save-note { background:#fbfcf9; line-height:1.7; }
.generation-banner { display:flex; align-items:center; gap:1rem; padding:1rem 1.5rem; background:#e6f1e5; color:#42613b; }
.generation-banner strong { font-size:1.125rem; font-weight:600; }
.generation-banner p { margin-top:0.25rem; font-size:1rem; }
.draft-spinner { display:inline-block; flex-shrink:0; width:1.2rem; height:1.2rem; border:2px solid currentColor; border-right-color:transparent; border-radius:50%; animation:draft-spin 900ms linear infinite; }
@keyframes draft-spin { to { transform:rotate(360deg); } }
@media(min-width:1280px) { .writing-brief { position:sticky; top:6rem; } .focus-writing .manuscript-panel { max-width:72rem; margin:0 auto; } }
@media(max-width:640px) { .manuscript-editor :deep(.tiptap) { min-height:22rem; } .manuscript-file-actions { width:100%; } .manuscript-file-actions button { flex:1 1 auto; } }

</style></head><body><h1>${heading}</h1>${editor.value.getHTML()}</body></html>`
  const url = URL.createObjectURL(new Blob([html], { type: 'text/html;charset=utf-8' }))
  const link = document.createElement('a')
  link.href = url
  link.download = (title.value.trim().replace(/[\\/:*?"<>|\x00-\x1f]/g, '_').slice(0, 80) || '文章') + '.html'
  link.click()
  URL.revokeObjectURL(url)
  exportMessage.value = '已导出 HTML，保留当前排版格式'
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
  <div class="creation-studio space-y-6" :class="{ 'focus-writing': focused }">
    <DraftStatus :state="localDraft.state.value" :at="localDraft.savedAt.value" :recovery="localDraft.hasRecovery.value" @recover="localDraft.recover" @discard="localDraft.discard" />
    <div class="creation-heading">
      <div>
        <h2 class="page-main-title">先把主题定下来。</h2>
        <p>选好参考资料，写完草稿后，再检查关键说法。</p>
      </div>
      <ol class="creation-steps" aria-label="创作流程">
        <li><span>01</span><strong>主题与资料</strong></li>
        <li><span>02</span><strong>文章草稿</strong></li>
        <li><span>03</span><strong>依据核查</strong></li>
      </ol>
      <p v-if="recovered" role="status" class="mt-3 text-sm text-brand-700">已恢复上次登录时保留的草稿。</p>
    </div>

    <CreationJobs v-show="!focused" ref="jobs" :signal="controller.signal" @select="importJob" />
    <div class="grid items-start gap-6" :class="focused ? 'grid-cols-1' : 'xl:grid-cols-[320px_minmax(0,1fr)]'">
      <form v-show="!focused" class="writing-brief panel min-w-0 space-y-5 p-5 sm:p-6" @submit.prevent="generate">
        <div class="brief-heading"><span class="brief-number">01 /</span><div><h3 class="text-base font-semibold text-ink-950">写作准备</h3></div></div>
        <label for="article-title" class="block text-sm font-medium text-ink-700">创作主题
          <textarea id="article-title" v-model="title" rows="3" required minlength="2" maxlength="1000"
                    class="field mt-2 resize-y" placeholder="例如：青禾图书馆的开放与阅读活动"></textarea>
        </label>
        <details class="brief-options rounded-xl border border-ink-100 p-3">
          <summary class="cursor-pointer text-sm text-ink-600">调整体裁、读者和字数</summary>
          <div class="mt-4 space-y-4">
            <label class="block text-sm text-ink-700">文章体裁<input v-model="format" maxlength="100" class="field mt-2" /></label>
            <label class="block text-sm text-ink-700">目标读者<input v-model="audience" maxlength="100" class="field mt-2" /></label>
            <label class="block text-sm text-ink-700">目标字数<input v-model.number="length" type="number" required min="1" max="5000" class="field mt-2" /></label>
          </div>
        </details>
        <label class="block text-sm text-ink-700">参考素材范围<select v-model="sharedMode" class="field mt-2" :disabled="busy"><option value="all">全部可用素材</option><option value="selected">选择素材</option><option value="none">不使用素材</option></select></label>

            <SharedMaterialPicker :personal="materials" v-if="sharedMode === 'selected'" v-model="selectedSharedIds" :disabled="busy" />
            <p v-if="sharedMode === 'selected' && !selectedSharedIds.length" class="text-sm text-amber-800">请选择素材，或切换为全部可用素材。</p>
        <label v-if="sharedMode !== 'none'" class="block text-sm text-ink-700">查找方式
          <select v-model="mode" aria-label="检索方式" :disabled="busy" class="field mt-2">
            <option value="keyword">按关键词查找</option>
            <option value="semantic">按语义查找</option>
          </select>
        </label>
        <p v-if="materialsLoading" role="status" class="text-sm text-ink-500">正在读取素材…</p>
        <p v-if="materialsError" role="alert" class="text-sm text-rose-700">素材暂时无法读取，可直接写作。
          <button type="button" class="underline" @click="loadMaterials">重新读取</button>
        </p>
        <button type="submit" class="btn-primary w-full" :disabled="busy || title.trim().length < 2 || title.trim().length > 1000">
          <AppIcon v-if="!busy" name="write" class="h-5 w-5" /><span v-else class="draft-spinner" aria-hidden="true"></span>{{ busy ? '正在生成文章…' : '生成文章' }}
        </button>
        <p v-if="error" role="alert" class="rounded-xl bg-rose-50 p-3 text-sm leading-6 text-rose-700">{{ error }}</p>
        <p class="text-sm leading-5 text-ink-400">主题和所选资料会一起用于起草。</p>
        <div v-if="!title.trim()" class="space-y-2 border-t border-ink-100 pt-4">
          <p class="text-sm text-ink-500">试试这些主题</p>
          <button v-for="idea in topicIdeas" :key="idea" type="button" class="block w-full rounded-lg px-2 py-2 text-left text-sm leading-5 text-brand-700 hover:bg-brand-50" @click="title = idea">{{ idea }} →</button>
        </div>
      </form>

      <div class="min-w-0 space-y-5">
        <section class="manuscript-panel panel min-w-0 overflow-hidden" aria-label="文章正文">
          <div class="manuscript-header flex flex-wrap items-center justify-between gap-3 border-b border-ink-100 px-5 py-4 sm:px-6">
            <div class="flex flex-wrap items-center gap-3"><div><h3 class="text-base font-semibold text-ink-950">文章正文</h3></div><button type="button" class="btn-secondary text-sm" :aria-pressed="focused" @click="focused = !focused">{{ focused ? '返回创作设置' : '专注编辑' }}</button></div>
            <div class="manuscript-file-actions flex flex-wrap gap-2">
              <button type="button" class="btn-primary px-3 py-2 text-sm" :disabled="!editor || editor.isEmpty || busy || saving" @click="saveWork">{{ saving ? '正在保存…' : workId ? '保存修改' : '保存到作品' }}</button>
              <button type="button" class="btn-secondary px-3 py-2 text-sm" :disabled="!editor || editor.isEmpty || busy" @click="copyArticle"><AppIcon name="works" class="h-4 w-4" />复制正文</button>
              <button type="button" class="btn-secondary px-3 py-2 text-sm" :disabled="!editor || editor.isEmpty || busy" @click="downloadArticle">下载文章</button>
              <button type="button" class="btn-secondary px-3 py-2 text-sm" :disabled="!editor || editor.isEmpty || busy" @click="downloadFormattedArticle">导出 HTML</button>
            </div>
          </div>
          <EditorToolbar :editor="editor" />
          <div v-if="busy" class="generation-banner" role="status"><span class="draft-spinner" aria-hidden="true"></span><div><strong>正在整理这篇草稿</strong><p>提交后可在“我的创作任务”查看进度和导入正文。</p></div></div>
          <div class="manuscript-editor">
            <div class="draft-paper">
              <div class="paper-running-head"><label class="article-name-field" for="article-name"><span>文章名称</span><input id="article-name" v-model="title" type="text" maxlength="255" placeholder="点击输入文章名称" autocomplete="off" /></label><span>正文稿</span></div>
              <div class="paper-body" :class="{ 'show-editor-hint': showEditorHint }">
                <EditorContent :editor="editor" />
              </div>
              <div class="paper-ending" aria-hidden="true"><span></span><AppIcon name="works" class="h-4 w-4" /><span></span></div>
            </div>
          </div>
          <p class="manuscript-save-note border-t border-ink-100 px-5 py-3 text-sm leading-5 text-ink-500 sm:px-6">作品保存会保留正文与字体排版；复制正文和 TXT 下载仅保留文字，带排版的文件请导出 HTML。编辑草稿自动保存在此浏览器，正式归档请保存到作品。</p>
        </section>
        <p v-if="exportMessage" role="status" class="px-1 text-sm text-brand-700">{{ exportMessage }}</p>
        <section v-if="applied" class="panel p-5 sm:p-6" aria-label="生成结果">
          <details open>
            <summary class="cursor-pointer text-sm font-medium text-brand-800">文章依据与核查结果</summary>
            <p class="my-4 text-sm leading-5 text-ink-500">以下核查针对生成时的草稿快照，编辑后的正文需重新核查。</p>
            <ResearchResults :sources="applied.sources" :verification="applied.verification" />
          </details>
        </section>
        <ArticleAssistant :editor="editor" :generating="busy" @title="title = $event" />
        <p class="px-1 text-sm leading-6 text-ink-500">发布前请人工核对关键事实和引用，核查结果仅作为辅助。</p>
      </div>
    </div>
    <SaveWorkDialog v-if="saveOpen" :payload="{ title: title.trim() || '未命名文章', content: editor?.getText().trim() || '', project_id: projectId, kind: 'article', data: { doc: editor?.getJSON() || { type: 'doc', content: [] } } }" :work-id="workId" @saved="savedWork" @cancel="saveOpen = false" />
  </div>
</template>

<style scoped>
.creation-heading {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  align-items: end;
  gap: 1.5rem;
  padding: 0.5rem 0.25rem 1.25rem;
  border-bottom: 1px solid #d9e2de;
}
.creation-heading h2 {
  margin: 0;
  color: #202822;
  font-family: 'Noto Serif SC', 'Songti SC', STSong, SimSun, serif;
  font-size: clamp(2rem, 4vw, 3rem);
  font-weight: 650;
  letter-spacing: -0.065em;
  line-height: 1.25;
}
.creation-heading > div > p {
  margin: 0.65rem 0 0;
  color: #68746e;
  font-size: 1.125rem;
  line-height: 1.7;
}
.creation-steps {
  display: flex;
  align-items: center;
  gap: 0;
  margin: 0;
  padding: 0;
  list-style: none;
}
.creation-steps li {
  display: flex;
  align-items: center;
  gap: 0.45rem;
  padding: 0 0.8rem;
  border-right: 1px solid #d9e2de;
  color: #63736b;
  font-size: 1rem;
  white-space: nowrap;
}
.creation-steps li:first-child { padding-left: 0; }
.creation-steps li:last-child { padding-right: 0; border-right: 0; }
.creation-steps span {
  color: #5e927e;
  font-family: Georgia, 'Times New Roman', serif;
  font-size: 1.25rem;
  font-style: italic;
}
.creation-steps strong { font-weight: 550; }
.field {
  @apply block w-full min-w-0 rounded-xl border border-ink-200 bg-white px-3 py-2.5 text-sm text-ink-800 transition placeholder:text-ink-400 focus:border-brand-400;
}
.manuscript-editor :deep(.tiptap) {
  min-height: 340px;
  padding: 1.5rem;
  overflow-wrap: anywhere;
}
.manuscript-editor :deep(.guide-focus) {
  border-radius: 0.5rem;
  background: #e9f5f1;
  outline: 3px solid #b7dbd0;
  transition: background-color 250ms ease;
}
@media (max-width: 640px) {
  .creation-heading { grid-template-columns: 1fr; align-items: start; gap: 1rem; }
  .creation-steps { flex-wrap: wrap; row-gap: 0.6rem; }
  .creation-steps li { padding: 0 0.55rem; }
  .creation-steps li:first-child { padding-left: 0; }
  .manuscript-editor :deep(.tiptap) { min-height: 220px; }
}

.brief-heading { display:flex; gap:0.85rem; align-items:center; padding-bottom:1.2rem; border-bottom:1px solid #d8e3d4; }
.brief-number { font-family:Georgia,serif; font-size:1.8rem; font-style:italic; color:#71916a; }
.brief-heading p { margin-top:0.25rem; font-size:1rem; color:#788b70; }
.writing-brief { border-color:#cfddc9; background:#fcfdfb; }
.writing-brief .field { border-radius:0.5rem; border-color:#c8d6c3; line-height:1.65; }
.writing-brief textarea.field { min-height:9rem; background:#fff; }
.brief-options { background:#f3f7f0; border-color:#d5e1ce; }
.brief-options summary { color:#527049; }
.manuscript-panel { border-color:#cbd9c5; border-radius:0.8rem; }
.manuscript-header { background:#fff; }
.manuscript-label { margin:0 0 0.25rem; color:#7b8d72; font-size:1rem; }
.manuscript-file-actions button { font-size:1.0625rem; }
.manuscript-editor { padding:clamp(0.75rem,2.5vw,2.5rem); background:#edf2e9; }
.draft-paper { max-width:52rem; margin:0 auto; border:1px solid #dce3d4; border-left:4px solid #d1dcc8; background:white; box-shadow:0 5px 0 #dce5d6,0 10px 25px -18px #29402650; }
.paper-running-head { display:flex; justify-content:space-between; align-items:center; gap:1rem; margin:0 clamp(1rem,3vw,2.5rem); padding:1rem 0; border-bottom:1px solid #e4e9de; color:#829078; font-size:1rem; }
.article-name-field { display:flex; flex:1; min-width:0; flex-direction:column; gap:0.4rem; }
.article-name-field > span { font-size:1rem; color:#829078; }
.article-name-field input { width:100%; min-width:0; padding:0.55rem 0.7rem; border:1px solid #cfddc4; border-radius:0.4rem; background:#fbfdf8; color:#36512d; font-family:'Songti SC',SimSun,serif; font-size:1.4rem; line-height:1.5; }
.article-name-field input:focus { outline:2px solid #90b47a; outline-offset:2px; background:#fff; }
.article-name-field input::placeholder { color:#93a28a; }
.paper-running-head > span:last-child { flex-shrink:0; }
.manuscript-editor :deep(.tiptap) { min-height:28rem; padding:1.75rem clamp(1rem,3vw,2.5rem); line-height:1.9; }
.paper-body.show-editor-hint :deep(.tiptap:not(:focus-within) > p:first-child::before) {
  content:'在这里开始写作，也可以在左侧设定主题生成草稿。';
  float:left; height:0; max-width:100%; color:#91a286; pointer-events:none;
  font-size:1.125rem; font-weight:400; line-height:inherit;
}
.paper-ending { display:flex; gap:0.65rem; align-items:center; justify-content:center; padding:1.5rem; color:#bccab1; }
.paper-ending > span { width:2rem; height:1px; background:#d8e1d0; }
.manuscript-save-note { background:#fbfcf9; line-height:1.7; }
.generation-banner { display:flex; align-items:center; gap:1rem; padding:1rem 1.5rem; background:#e6f1e5; color:#42613b; }
.generation-banner strong { font-size:1.125rem; font-weight:600; }
.generation-banner p { margin-top:0.25rem; font-size:1rem; }
.draft-spinner { display:inline-block; flex-shrink:0; width:1.2rem; height:1.2rem; border:2px solid currentColor; border-right-color:transparent; border-radius:50%; animation:draft-spin 900ms linear infinite; }
@keyframes draft-spin { to { transform:rotate(360deg); } }
@media(min-width:1280px) { .writing-brief { position:sticky; top:6rem; } .focus-writing .manuscript-panel { max-width:72rem; margin:0 auto; } }
@media(max-width:640px) { .manuscript-editor :deep(.tiptap) { min-height:22rem; } .manuscript-file-actions { width:100%; } .manuscript-file-actions button { flex:1 1 auto; } }

</style>
