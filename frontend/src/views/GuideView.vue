<script setup lang="ts">
import { computed, nextTick, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { api, type Source } from '@/api/client'
import { guidesApi, type GuideCard, type GuideRequest, type GuideVerification } from '@/api/guides'
import { worksApi, type Work, type SavedGuide } from '@/api/works'
import SaveWorkDialog from '@/components/SaveWorkDialog.vue'
import DraftStatus from '@/components/DraftStatus.vue'
import { useLocalRecovery } from '@/composables/useLocalRecovery'
import { useAuthStore } from '@/stores/auth'
import { rememberEditing } from '@/utils/editingHistory'
import AppIcon from '@/components/AppIcon.vue'
import GuideWelcome from '@/components/GuideWelcome.vue'
import SourcePreview from '@/components/SourcePreview.vue'
import SharedCategorySelect from '@/components/SharedCategorySelect.vue'

interface DisplayCard {
  searchQuery: string
  result: GuideCard
  explanation: string
  editing: boolean
  needsReview: boolean
  checking: boolean
  retrying: boolean
  actionError: string
}

const route = useRoute()
const router = useRouter()
const works = ref<Work[]>([])
const sources = ref<Source[]>([])
const workId = ref('')
const sourceScope = ref<'all' | 'selected' | 'none'>('all')
const selectedSourceIds = ref<string[]>([])
const audience = ref('普通读者')
const cardCount = ref(3)
const retrievalScope = ref<'library' | 'web' | 'mixed'>('library')
const mode = ref<'keyword' | 'semantic'>('keyword')
const sharedCategory = ref('')
const cards = ref<DisplayCard[]>([])
const activeCardIndex = ref(0)
const sourcePreview = ref<Source>()
const lastRequest = ref<GuideRequest>()
const loading = ref(true)
const generating = ref(false)
const loadError = ref('')
const sourceError = ref('')
const error = ref('')
const message = ref('')
const savedWorkId = ref<string>()
const savedProjectId = ref<string | null>(null)
const saveOpen = ref(false)
const savedTitle = ref('')
const guideSnapshot = computed<SavedGuide>(() => ({ work_id: workId.value, cards: cards.value.map(card => card.result), needs_review: cards.value.map(card => card.needsReview) }))
function savedGuide(work: Work) {
  savedWorkId.value = work.id
  savedProjectId.value = work.project_id ?? null
  savedTitle.value = work.title
  saveOpen.value = false
  message.value = '导读已保存到作品，可从项目中继续阅读和编辑。'
  localDraft.archived()
}

const statusLabels = {
  verified: '有证据支持',
  partial: '部分支持或存疑',
  not_verified: '尚缺独立资料支持',
} as const

const failureStepLabels = {
  research: '资料检索',
  writer: '解释生成',
  verification: '事实核查',
} as const

function hasReferences(card: DisplayCard) {
  return !!(card.result.web_evidence?.length || card.result.evidence.length)
}
function referenceSummary(excerpt: string) {
  const clean = excerpt.replace(/\*\*|#{1,6}\s/g, '').replace(/\s+/g, ' ').trim()
  const sentence = clean.match(/^.{20,}?[。！？.!?](?:\s|$)/u)?.[0] || clean
  return sentence.length > 120 ? sentence.slice(0, 120) + '…' : sentence
}
const referenceCount = computed(() => cards.value.filter(hasReferences).length)
const attentionCount = computed(() => cards.value.filter(card => card.needsReview || card.result.status !== 'completed' || card.result.web_checks?.some(check => check.verdict === 'contradicted')).length)

function researchReason(result: GuideCard) {
  if (result.web_warning) return result.web_warning
  if (result.web_evidence?.length) return `联网找到 ${result.web_evidence.length} 条网页摘要，${result.web_evidence.filter(e => e.cited).length} 条被回答引用；摘要不等于网页全文或事实验证。`
  if (result.research_scope === 'article_only') return '本卡生成时选择了不使用素材，尚未进行独立资料核查。'
  if (result.retrieved_count === 0) return '素材库未检索到匹配片段，请调整关键词、切换语义检索或补充资料。'
  if (result.retrieved_count && !result.evidence.length) return `检索到 ${result.retrieved_count} 条片段，但未被回答选作引用；请调整检索词或补充更相关资料。`
  if (!result.evidence.length) return '当前卡没有可用引用；旧导读未记录检索过程，可重新检索获取详情。'
  return `本卡引用 ${result.evidence.length} 条素材片段，支持程度请结合核查详情和原文判断。`
}
async function refreshSources() {
  try { await loadSources(); message.value = '素材列表已刷新，请选择范围后重新检索本卡。' }
  catch (err) { sourceError.value = errorText(err, '素材列表刷新失败。') }
}
function errorText(value: unknown, fallback: string) {
  return value instanceof Error ? value.message : fallback
}

function queryValues(value: unknown): string[] {
  if (typeof value === 'string') return value.split(',').filter(Boolean)
  if (Array.isArray(value)) return value.filter((item): item is string => typeof item === 'string')
  return []
}

async function loadSources() {
  const rows: Source[] = []
  let page: Source[]
  do {
    page = await api.listSources(100, rows.length)
    rows.push(...page)
  } while (page.length === 100)
  sources.value = rows.filter(source => source.kind === 'fact' && source.status === 'ready')
}

async function load() {
  loading.value = true
  loadError.value = ''
  sourceError.value = ''
  try {
    works.value = (await worksApi.list()).filter(work => !work.kind || work.kind === 'article')
    const requestedWork = typeof route.query.workId === 'string' ? route.query.workId : ''
    workId.value = works.value.some(work => work.id === requestedWork)
      ? requestedWork
      : works.value[0]?.id ?? ''
  } catch (err) {
    loadError.value = errorText(err, '作品暂时无法读取，请重试。')
  }

  try {
    await loadSources()
    const requestedSources = queryValues(route.query.sourceIds)
      .filter(id => sources.value.some(source => source.id === id))
    if (requestedSources.length) {
      sourceScope.value = 'selected'
      selectedSourceIds.value = requestedSources
    }
  } catch (err) {
    sourceError.value = errorText(err, '素材列表暂时无法读取；仍可使用文章内容生成导读。')
  }
  if (typeof route.query.savedWorkId === 'string') {
    try {
      const saved = await worksApi.get(route.query.savedWorkId)
      if (saved.kind !== 'guide' || !saved.data) throw new Error('这份作品不是互动导读。')
      const snapshot = saved.data as SavedGuide
      if (!works.value.some(work => work.id === snapshot.work_id)) {
        try { works.value.push(await worksApi.get(snapshot.work_id)) }
        catch { message.value = '原文章不可用，仍可查看与编辑已保存的导读；原文定位和重试可能不可用。' }
      }
      workId.value = snapshot.work_id
      await nextTick()
      cards.value = snapshot.cards.map((card, index) => ({ ...toDisplayCard(card), needsReview: snapshot.needs_review[index] }))
      savedWorkId.value = saved.id
      savedProjectId.value = saved.project_id ?? null
      savedTitle.value = saved.title
      await nextTick()
      jumpToCard(Math.min(Math.max(0, Number(route.query.cardIndex) || 0), cards.value.length - 1))
    } catch (err) { error.value = errorText(err, '导读读取失败，请重试。') }
  }
  loading.value = false
}

function toDisplayCard(result: GuideCard): DisplayCard {
  return {
    searchQuery: result.question,
    result,
    explanation: result.explanation ?? '',
    editing: false,
    needsReview: false,
    checking: false,
    retrying: false,
    actionError: '',
  }
}

function requestPayload(): GuideRequest {
  return {
    retrieval_scope: retrievalScope.value,
    work_id: workId.value,
    source_ids: sourceScope.value === 'all'
      ? null
      : sourceScope.value === 'none'
        ? []
        : selectedSourceIds.value,
    audience: audience.value.trim(),
    card_count: cardCount.value,
    mode: mode.value,
    shared_categories: sharedCategory.value ? [sharedCategory.value] : null,
  }
}

async function generate() {
  if (generating.value || !workId.value) return
  if (retrievalScope.value !== 'web' && sourceScope.value === 'selected' && selectedSourceIds.value.length === 0) {
    error.value = '请至少选择一份参考素材，或改为搜索全部素材。'
    return
  }
  generating.value = true
  error.value = ''
  message.value = ''
  cards.value = []
  activeCardIndex.value = 0
  const payload = requestPayload()
  lastRequest.value = payload
  try {
    const response = await guidesApi.generate(payload)
    cards.value = response.cards.map(toDisplayCard)
    savedWorkId.value = undefined
    savedTitle.value = ''
    savedProjectId.value = works.value.find(work => work.id === workId.value)?.project_id ?? (typeof route.query.projectId === 'string' ? route.query.projectId : null)
    if (response.status === 'failed') error.value = '导读卡生成失败；可在失败卡片上单独重试。'
    else if (response.status === 'partial') message.value = '部分卡片未生成，已保留其他结果。'
  } catch (err) {
    error.value = errorText(err, '暂时无法生成导读，请重试。')
  } finally {
    generating.value = false
  }
}

function saveEdit(card: DisplayCard) {
  if (!card.explanation.trim()) return
  card.result.explanation = card.explanation.trim()
  card.needsReview = true
  card.editing = false
  card.actionError = ''
}

function cancelEdit(card: DisplayCard) {
  card.explanation = card.result.explanation ?? ''
  card.editing = false
}

async function recheck(card: DisplayCard) {
  if (card.result.web_evidence?.length) return retryCard(card)
  if (!card.result.evidence.length || !card.result.short_answer || card.checking) return
  card.checking = true
  card.actionError = ''
  try {
    const verification = await guidesApi.verify(
      `${card.result.short_answer}\n${card.result.explanation ?? ''}`,
      card.result.evidence.map(item => item.chunk_id),
      card.result.evidence.map(item => item.source_id),
    )
    const evidenceIds = Object.fromEntries(
      card.result.evidence.map((item, index) => [`E${index + 1}`, item.evidence_id]),
    )
    card.result.verification = {
      ...verification,
      verification_notes: verification.verification_notes.map(note => ({
        ...note,
        evidence_ids: note.evidence_ids.map(id => evidenceIds[id] ?? id),
      })),
    }
    card.needsReview = false
  } catch (err) {
    card.actionError = errorText(err, '重新核查失败，请重试。')
  } finally {
    card.checking = false
  }
}

async function retryCard(card: DisplayCard) {
  if (card.retrying || card.checking) return
  if (card.editing || card.needsReview) {
    if (!window.confirm('重新检索将重写这张卡的回答和解释，当前修改会被替换，继续吗？')) return
  }
  if (retrievalScope.value !== 'web' && sourceScope.value === 'selected' && !selectedSourceIds.value.length) {
    card.actionError = '请先选择参考素材。'
    return
  }
  card.retrying = true
  card.actionError = ''
  try {
    const result = await guidesApi.retryCard({
      ...requestPayload(),
      search_query: card.searchQuery.trim(),
      question: card.result.question,
      paragraph_index: card.result.paragraph_index,
    })
    const index = cards.value.indexOf(card)
    if (index >= 0) cards.value[index] = toDisplayCard(result)
  } catch (err) {
    card.actionError = errorText(err, '重试失败，请稍后再试。')
  } finally {
    card.retrying = false
  }
}

function verificationStatus(card: DisplayCard): GuideVerification['status'] | undefined {
  if (card.needsReview) return undefined
  return card.result.verification?.status
}

function previewSource(sourceId: string) {
  sourcePreview.value = sources.value.find(source => source.id === sourceId)
}

function openParagraph(card: DisplayCard) {
  void router.push({
    name: 'creation',
    query: { workId: workId.value, paragraphIndex: String(card.result.paragraph_index) },
  })
}

function jumpToCard(index: number) {
  activeCardIndex.value = Math.max(0, Math.min(cards.value.length - 1, index))
}

watch(
  [workId, sourceScope, selectedSourceIds, audience, cardCount, mode],
  () => {
    if (!cards.value.length) return
    cards.value = []
    activeCardIndex.value = 0
    lastRequest.value = undefined
    message.value = '设置已更新，请重新生成导读。'
  },
  { deep: true },
)

function exportText() {
  if (!cards.value.length) return ''
  const work = works.value.find(item => item.id === workId.value)
  const sections = cards.value.map((card, index) => {
    const result = card.result
    const status = card.needsReview
      ? '待复核'
      : result.status === 'failed'
        ? '生成失败'
        : result.verification
          ? statusLabels[result.verification.status]
          : '未核查'
    const evidence = result.evidence.length
      ? result.evidence.map(item => `- ${item.title}${item.page_number ? `（第 ${item.page_number} 页）` : ''}：${item.excerpt}`).join('\n')
      : '- 当前没有可引用的素材证据。'
    return [
      `## ${index + 1}. ${result.question}`,
      `**快速回答：** ${result.short_answer ?? '暂未生成'}`,
      `**深入解释：** ${result.explanation ?? result.error_message ?? '暂未生成'}`,
      `**核查状态：** ${status}`,
      '**参考资料：**',
      evidence,
      ...(result.web_evidence || []).map(item => `- 联网摘要 ${item.evidence_id}：${item.title}\n${item.url}\n${item.excerpt}\n检索时间：${item.retrieved_at}`),
      ...(result.web_checks || []).map(check => `- ${check.scope === 'article' ? '文章原文' : '生成回答'}：${check.claim}\n结论：${{ supported: '资料支持', contradicted: '与资料矛盾', insufficient: '证据不足' }[check.verdict]}\n${check.reason}\n证据：${check.quote} ${check.evidence_id || ''}\n更正建议：${check.correction}`),
      result.web_warning || '',
    ].join('\n\n')
  })
  return `# ${work?.title ?? '互动知识导读'}\n\n${sections.join('\n\n---\n\n')}`
}

async function copyGuide() {
  try {
    await navigator.clipboard.writeText(exportText())
    message.value = '导读已复制。'
  } catch {
    error.value = '复制失败，请使用下载导读。'
  }
}

function downloadGuide() {
  const text = exportText()
  if (!text) return
  const work = works.value.find(item => item.id === workId.value)
  const blob = new Blob([text], { type: 'text/markdown;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = `${(work?.title ?? '互动知识导读').replace(/[\\/:*?"<>|\x00-\x1f]/g, '_').slice(0, 80)}-导读.md`
  link.click()
  URL.revokeObjectURL(url)
  message.value = '导读 Markdown 已下载。'
}

const ownerId = useAuthStore().user?.id || ''
const localDraft = useLocalRecovery(`guide:${route.query.savedWorkId || route.query.workId || 'new:' + (route.query.projectId || '')}`, () => {
  if (!cards.value.length) return null
  rememberEditing(ownerId, savedWorkId.value, activeCardIndex.value, `问题卡 ${activeCardIndex.value + 1}`)
  return { workId: workId.value, cards: cards.value.map(card => ({ result: card.result, explanation: card.explanation, editing: card.editing, needsReview: card.needsReview })), active: activeCardIndex.value, savedWorkId: savedWorkId.value, projectId: savedProjectId.value, title: savedTitle.value }
}, async value => {
  if (!Array.isArray(value.cards) || !value.cards.length || !value.cards.every(card => card.result && Array.isArray(card.result.evidence))) throw new Error('invalid draft')
  workId.value = value.workId
  await nextTick()
  cards.value = value.cards.map(card => ({ ...toDisplayCard(card.result), ...card }))
  activeCardIndex.value = Math.max(0,Math.min(cards.value.length - 1, Number(value.active) || 0))
  savedWorkId.value = value.savedWorkId
  savedProjectId.value = value.projectId
  savedTitle.value = value.title
  await nextTick()
  jumpToCard(activeCardIndex.value)
}, () => !loading.value && !generating.value)
watch(() => route.query.savedWorkId, load, { immediate: true })
</script>

<template>
  <div class="space-y-6">
    <DraftStatus :state="localDraft.state.value" :at="localDraft.savedAt.value" :recovery="localDraft.hasRecovery.value" @recover="localDraft.recover" @discard="localDraft.discard" />
    <header class="guide-heading"><div><h2>从文章里，找到值得追问的问题。</h2><p class="guide-heading-description">提炼问题，结合资料解释，再核对每个关键说法。</p></div><div class="guide-heading-mark" aria-hidden="true"><AppIcon name="guide" class="h-9 w-9" /></div></header>
    <p v-if="loadError" role="alert" class="rounded-xl bg-rose-50 p-4 text-sm text-rose-700">{{ loadError }}</p>

    <div class="grid items-start gap-6 xl:grid-cols-[380px_minmax(0,1fr)]">
      <form class="guide-brief panel min-w-0 space-y-5 p-5 sm:p-6" @submit.prevent="generate">
        <div>
          <div class="flex items-center gap-3">
            <span class="grid h-10 w-10 place-items-center rounded-xl bg-brand-50 text-brand-700" aria-hidden="true">
              <svg viewBox="0 0 24 24" fill="none" class="h-5 w-5"><path d="M5 6.5h8a3 3 0 0 1 3 3v9H8a3 3 0 0 1-3-3v-9Z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" /><path d="M16 9.5a3 3 0 0 1 3-3h.5v9a3 3 0 0 1-3 3H13m-5-8h4m-4 3h4" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" /></svg>
            </span>
            <div>
              <h3 class="panel-heading">创建导读</h3>
              <p class="panel-caption">选择作品和参考范围，生成 3–5 张阅读卡。</p>
            </div>
          </div>
        </div>

        <label for="guide-work" class="block text-sm font-medium text-ink-700">选择文章
          <select id="guide-work" v-model="workId" class="field mt-2" :disabled="loading || generating || !works.length">
            <option v-for="work in works" :key="work.id" :value="work.id">{{ work.title }}</option>
          </select>
        </label>
        <div v-if="workId && works.find(work => work.id === workId)" class="guide-work-note"><AppIcon name="works" class="h-5 w-5" /><span>已选正文 · {{ Array.from((works.find(work => work.id === workId)?.content || '').replace(/\s/g, '')).length }} 字</span></div>

        <div class="grid gap-4 sm:grid-cols-[minmax(0,1fr)_128px]">
          <label for="guide-audience" class="block text-sm font-medium text-ink-700">目标读者
            <input id="guide-audience" v-model="audience" maxlength="100" class="field mt-2" :disabled="generating" placeholder="例如：普通读者" />
          </label>

          <label for="guide-card-count" class="block text-sm font-medium text-ink-700">卡片数量
            <select id="guide-card-count" v-model.number="cardCount" class="field mt-2" :disabled="generating">
              <option :value="3">3 张</option>
              <option :value="4">4 张</option>
              <option :value="5">5 张</option>
            </select>
          </label>
        </div>

        <label class="block">检索来源<select v-model="retrievalScope" aria-label="导读检索来源" class="field mt-2" :disabled="generating"><option value="library">本地素材库</option><option value="web">联网搜索（DDGS）</option><option value="mixed">本地 + 联网</option></select></label>
        <SharedCategorySelect v-model="sharedCategory" :disabled="generating" />
        <p v-if="retrievalScope !== 'library'" class="text-sm text-ink-600">会发送问题或检索词进行联网搜索，不会自动上传整篇文章。无需搜索 API Key。</p>
        <fieldset v-if="retrievalScope !== 'web'" class="space-y-3">
          <legend class="text-sm font-medium text-ink-700">参考素材范围</legend>
          <div class="grid gap-2">
          <label class="guide-scope" :class="{ 'is-selected': sourceScope === 'all' }">
            <input v-model="sourceScope" class="sr-only" type="radio" value="all" :disabled="generating" />
            <span class="guide-scope-title">全部素材</span>
            <span class="guide-scope-caption">在已就绪资料中查找</span>
          </label>
          <label class="guide-scope" :class="{ 'is-selected': sourceScope === 'selected' }">
            <input v-model="sourceScope" class="sr-only" type="radio" value="selected" :disabled="generating || !sources.length" />
            <span class="guide-scope-title">选择素材</span>
            <span class="guide-scope-caption">只引用你勾选的资料</span>
          </label>
          <label class="guide-scope" :class="{ 'is-selected': sourceScope === 'none' }">
            <input v-model="sourceScope" class="sr-only" type="radio" value="none" :disabled="generating" />
            <span class="guide-scope-title">不使用素材</span>
            <span class="guide-scope-caption">仅根据文章内容生成</span>
          </label>
          </div>
          <Transition name="guide-expand">
            <div v-if="sourceScope === 'selected'" class="guide-source-list">
              <label v-for="source in sources" :key="source.id" class="guide-source-row">
                <input v-model="selectedSourceIds" type="checkbox" :value="source.id" :disabled="generating" />
                <span class="min-w-0 flex-1 break-words">{{ source.title }}</span>
                <svg v-if="selectedSourceIds.includes(source.id)" aria-hidden="true" viewBox="0 0 20 20" class="h-4 w-4 shrink-0 text-brand-700"><path d="m4 10 4 4 8-8" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" /></svg>
              </label>
              <p v-if="!sources.length" class="p-3 text-sm text-ink-500">还没有可检索的事实类素材。</p>
            </div>
          </Transition>
          <div v-if="sourceScope !== 'none'" class="grid grid-cols-2 gap-3">
            <label for="guide-search-mode" class="block text-sm font-medium text-ink-700">检索方式
              <select id="guide-search-mode" v-model="mode" class="field mt-2" :disabled="generating">
                <option value="keyword">关键词</option>
                <option value="semantic">语义</option>
              </select>
            </label>
            <div class="flex items-end pb-2 text-xs leading-5 text-ink-500">
              {{ mode === 'semantic' ? '按问题含义匹配相关片段' : '按问题关键词查找片段' }}
            </div>
          </div>
        </fieldset>

        <p v-if="sourceError" role="status" class="text-sm text-amber-800">{{ sourceError }}</p>
        <p v-if="retrievalScope === 'library' && (sourceScope === 'none' || (sourceScope === 'all' && !sources.length))" class="rounded-xl bg-amber-50 p-3 text-sm leading-6 text-amber-900">
          没有独立参考证据时仍可阅读文章解释，系统会明确提示尚未获得资料支持。
        </p>
        <p v-if="sourceScope === 'selected' && !selectedSourceIds.length" role="status" class="text-sm text-amber-800">
          请选择至少一份素材，或改为搜索全部素材。
        </p>

        <button type="submit" class="btn-primary w-full" :disabled="loading || generating || !workId || !audience.trim() || (retrievalScope !== 'web' && sourceScope === 'selected' && !selectedSourceIds.length)">
          <svg v-if="generating" aria-hidden="true" viewBox="0 0 24 24" class="h-4 w-4 animate-spin"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-opacity=".28" stroke-width="3" /><path d="M21 12a9 9 0 0 0-9-9" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" /></svg>
          <svg v-else aria-hidden="true" viewBox="0 0 24 24" class="h-4 w-4"><path d="m12 3 1.7 5.3L19 10l-5.3 1.7L12 17l-1.7-5.3L5 10l5.3-1.7L12 3Zm7 11 .8 2.2L22 17l-2.2.8L19 20l-.8-2.2L16 17l2.2-.8L19 14Z" fill="currentColor" /></svg>
          {{ generating ? '正在生成问题、检索资料并核查…' : '生成互动导读' }}
        </button>
        <p v-if="error" role="alert" class="rounded-xl bg-rose-50 p-3 text-sm leading-6 text-rose-700">{{ error }}</p>
        <p v-if="message" role="status" class="text-sm text-brand-700">{{ message }}</p>
      </form>

      <section class="min-w-0 space-y-4" aria-label="导读结果" :aria-busy="generating">
        <Transition name="guide-state" mode="out-in">
          <div v-if="loading" key="loading" class="guide-empty panel" role="status">
            <span class="guide-empty-mark"><svg aria-hidden="true" viewBox="0 0 24 24" class="h-6 w-6 animate-pulse"><path d="M5 6.5h8a3 3 0 0 1 3 3v9H8a3 3 0 0 1-3-3v-9Z" fill="none" stroke="currentColor" stroke-width="1.6" /><path d="M16 9.5a3 3 0 0 1 3-3h.5v9a3 3 0 0 1-3 3H13" fill="none" stroke="currentColor" stroke-width="1.6" /></svg></span>
            <h3 class="mt-4 text-lg font-semibold text-ink-900">正在读取你的作品</h3>
            <p class="mt-1 text-sm text-ink-500">马上就可以选择文章和参考资料。</p>
          </div>
          <GuideWelcome v-else-if="!works.length && !cards.length" key="no-works" :has-work="false" />
          <div v-else-if="generating" key="generating" class="guide-empty panel" role="status" aria-live="polite">
            <span class="guide-empty-mark"><svg aria-hidden="true" viewBox="0 0 24 24" class="h-6 w-6 animate-spin"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-opacity=".24" stroke-width="2.5" /><path d="M21 12a9 9 0 0 0-9-9" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" /></svg></span>
            <h3 class="mt-4 text-lg font-semibold text-ink-900">正在生成互动导读</h3>
            <p class="mt-1 max-w-md text-sm leading-6 text-ink-500">问题、解释和核查结果准备好后会显示在这里。</p>
            <span class="guide-indeterminate mt-6"><span></span></span>
          </div>
          <GuideWelcome v-else-if="!cards.length" key="start" :has-work="true" :title="works.find(work => work.id === workId)?.title" />
          <div v-else key="results" class="space-y-4">
            <div class="guide-results-head">
              <div class="min-w-0">
                <p class="text-xs font-semibold uppercase tracking-[0.12em] text-brand-700">导读已准备好</p>
                <h3 class="mt-1 truncate text-lg font-semibold text-ink-950">{{ works.find(item => item.id === workId)?.title }}</h3>
                <p class="mt-1 text-sm text-ink-500">可保存到创作项目，之后继续阅读、编辑解释与回查依据。</p>
              </div>
              <div class="flex flex-wrap gap-2">
                <button type="button" class="btn-primary" @click="saveOpen = true">{{ savedWorkId ? '保存修改' : '保存到作品' }}</button>
                <button type="button" class="btn-secondary" @click="copyGuide">
                  <svg aria-hidden="true" viewBox="0 0 20 20" class="h-4 w-4"><rect x="6.5" y="6.5" width="9" height="10" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.5" /><path d="M12.5 6V4.5A1.5 1.5 0 0 0 11 3H5.5A1.5 1.5 0 0 0 4 4.5v8A1.5 1.5 0 0 0 5.5 14H6" fill="none" stroke="currentColor" stroke-width="1.5" /></svg>
                  复制
                </button>
                <button type="button" class="btn-primary" @click="downloadGuide">
                  <svg aria-hidden="true" viewBox="0 0 20 20" class="h-4 w-4"><path d="M10 3.5v8m0 0 3-3m-3 3-3-3M4 13v2.5A1.5 1.5 0 0 0 5.5 17h9a1.5 1.5 0 0 0 1.5-1.5V13" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" /></svg>
                  下载导读
                </button>
              </div>
            </div>

            <p class="guide-research-notice">导读支持本地素材、联网搜索或混合检索。联网会将检索问题发送给外部搜索引擎；返回内容为网页摘要，引用不代表事实已独立核实。</p>
            <div class="guide-summary" aria-label="导读概览">
              <div><strong>{{ cards.length }}</strong><span>张问题卡</span></div>
              <div><strong>{{ referenceCount }}</strong><span>张附参考资料</span></div>
              <div><strong>{{ attentionCount }}</strong><span>项需要留意</span></div>
            </div>

            <nav v-if="cards.length > 1" class="guide-question-nav" aria-label="问题导航">
              <p class="guide-question-label">跳到问题</p>
              <div class="flex min-w-0 gap-2 overflow-x-auto pb-1">
                <button v-for="(card, index) in cards" :key="`${card.result.question}-nav`" type="button"
                  class="guide-question-link" :class="{ 'is-active': activeCardIndex === index }"
                  :aria-current="activeCardIndex === index ? 'location' : undefined" :aria-label="`跳到第 ${index + 1} 个问题：${card.result.question}`"
                  @click="jumpToCard(index)">
                  <span>{{ String(index + 1).padStart(2, '0') }}</span>{{ card.result.question }}
                </button>
              </div>
            </nav>

            <div class="reading-deck">
            <div class="deck-controls" aria-label="阅读卡翻页">
              <button type="button" class="btn-secondary" :disabled="activeCardIndex === 0" @click="jumpToCard(activeCardIndex - 1)">← 上一张</button>
              <span role="status" aria-live="polite">阅读卡 {{ activeCardIndex + 1 }} / {{ cards.length }}</span>
              <button type="button" class="btn-primary" :disabled="activeCardIndex >= cards.length - 1" @click="jumpToCard(activeCardIndex + 1)">下一张 →</button>
            </div>
            <div class="deck-pages">
              <article v-for="(card, index) in cards" v-show="index === activeCardIndex" :id="`guide-card-${index}`" :key="`${card.result.question}-${index}`" class="guide-result-card panel min-w-0 p-5 sm:p-6">
                <div class="flex flex-wrap items-start gap-3">
                  <span class="guide-card-number">{{ String(index + 1).padStart(2, '0') }}</span>
                  <h3 class="min-w-0 flex-1 pt-0.5 text-lg font-semibold leading-7 text-ink-950">{{ card.result.question }}</h3>
                  <span v-if="card.needsReview" class="guide-status is-review">待复核</span>
                  <span v-else-if="card.result.status === 'failed'" class="guide-status is-failed">生成失败</span>
                  <span v-else-if="card.result.web_checks?.length" class="guide-status" :class="card.result.web_checks.some(c => c.verdict === 'contradicted') ? 'is-failed' : 'is-reading'">{{ card.result.web_checks.some(c => c.verdict === 'contradicted') ? '存在资料矛盾' : card.result.web_checks.every(c => c.verdict === 'supported') ? '与联网资料一致' : hasReferences(card) ? '相关资料供参考' : '根据文章解释' }}</span>
                  <span v-else-if="card.result.verification?.status === 'verified'" class="guide-status is-verified">有证据支持</span>
                  <span v-else-if="hasReferences(card)" class="guide-status is-reading">相关资料供参考</span>
                  <span v-else-if="!card.result.evidence.length && !card.result.web_evidence?.length" class="guide-status is-reading">根据文章解释</span>
                  <span v-else-if="verificationStatus(card)" class="guide-status" :class="`is-${verificationStatus(card)}`">{{ statusLabels[verificationStatus(card)!] }}</span>
                </div>

                <div class="guide-paragraph mt-5">
                  <div class="flex items-center justify-between gap-3">
                    <p>文章第 {{ card.result.paragraph_index + 1 }} 段</p>
                    <button type="button" class="guide-inline-action" @click="openParagraph(card)">
                      定位原文 <svg aria-hidden="true" viewBox="0 0 16 16" class="h-3.5 w-3.5"><path d="M3 8h9m-4-4 4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /></svg>
                    </button>
                  </div>
                  <p class="mt-2 whitespace-pre-wrap text-sm leading-7 text-ink-700">{{ card.result.paragraph_text }}</p>
                </div>

                <div v-if="card.result.short_answer" class="mt-5"><h4 class="font-semibold text-brand-700">快速回答</h4><p class="guide-short-answer mt-2">{{ card.result.short_answer }}</p></div>
                <div v-else-if="card.result.status !== 'failed'" class="mt-5"><p>这张卡尚无答复，可单独生成。</p><button type="button" class="btn-primary mt-3" :disabled="card.retrying" @click="retryCard(card)">{{ card.retrying ? '生成答复中…' : '生成本卡答复' }}</button></div>
                <div v-if="card.result.status === 'failed'" role="alert" class="guide-failure mt-4">
                  <span v-if="card.result.failed_step">{{ failureStepLabels[card.result.failed_step] }}失败。 </span>{{ card.result.error_message }}
                  <button type="button" class="ml-2 font-semibold underline underline-offset-2" :disabled="card.retrying" @click="retryCard(card)">
                    {{ card.retrying ? '重试中…' : '重试这张卡' }}
                  </button>
                </div>

                <details v-if="card.result.explanation" class="guide-disclosure mt-4" :open="card.editing || undefined">
                  <summary><span>深入解释</span><svg aria-hidden="true" viewBox="0 0 20 20" class="guide-chevron"><path d="m5 7.5 5 5 5-5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" /></svg></summary>
                  <div v-if="card.editing" class="mt-4 space-y-3">
                    <textarea v-model="card.explanation" rows="6" class="field" aria-label="编辑导读解释"></textarea>
                    <div class="flex flex-wrap gap-2">
                      <button type="button" class="btn-primary" :disabled="!card.explanation.trim()" @click="saveEdit(card)">完成修改</button>
                      <button type="button" class="btn-secondary" @click="cancelEdit(card)">取消</button>
                    </div>
                  </div>
                  <div v-else class="mt-4">
                    <p class="whitespace-pre-wrap text-sm leading-7 text-ink-700">{{ card.result.explanation }}</p>
                    <div class="mt-4 flex flex-wrap gap-2">
                      <button type="button" class="btn-secondary" @click="card.editing = true">编辑解释</button>
                      <button v-if="card.needsReview && card.result.evidence.length" type="button" class="btn-primary" :disabled="card.checking" @click="recheck(card)">
                        {{ card.checking ? '正在核查…' : '重新核查' }}
                      </button>
                    </div>
                    <p v-if="card.needsReview && !card.result.evidence.length" role="status" class="mt-3 text-sm text-amber-800">
                      当前解释没有独立资料支持，可在下方补充检索，再重写并核查这张卡。
                    </p>
                  </div>
                </details>
                <details class="guide-disclosure mt-3">
                  <summary>补充资料与重新检索</summary>
                  <div class="mt-4 space-y-3">
                    <p class="text-sm text-ink-600">{{ researchReason(card.result) }} 原文章只用于解释，不作为独立事实证明。</p>
                    <label class="block">检索关键词<input v-model="card.searchQuery" class="field mt-2" maxlength="1000" aria-label="导读检索关键词" /></label>
                    <p class="text-sm text-ink-600">使用左侧当前选择的检索来源、素材范围和检索方式；将重新生成本卡的回答、解释及核查结果。</p>
                    <div class="flex flex-wrap gap-2">
                      <button type="button" class="btn-primary" :disabled="card.retrying || card.checking || generating" @click="retryCard(card)">{{ card.retrying ? '正在重新检索…' : '重新检索并核查本卡' }}</button>
                      <RouterLink :to="{ name: 'library' }" class="btn-secondary">添加参考资料</RouterLink>
                      <button type="button" class="btn-secondary" @click="refreshSources">刷新素材列表</button>
                    </div>
                  </div>
                </details>
                <p v-if="card.actionError" role="alert" class="mt-3 text-sm text-rose-700">{{ card.actionError }}</p>

                <details v-if="card.result.web_checks?.length" class="guide-disclosure mt-4" aria-label="联网逐条核查">
                  <summary>逐条对照结果（可选）</summary>
                  <h4 class="font-semibold">联网资料对照核查</h4>
                  <p class="text-sm text-ink-500">以下结论由模型对照检索摘要给出，不能替代网页全文和独立事实核查。</p>
                  <article v-for="(check, ci) in card.result.web_checks" :key="ci" class="guide-note" :class="'web-check-' + check.verdict">
                    <strong :class="check.verdict === 'supported' ? 'text-emerald-800' : check.verdict === 'contradicted' ? 'text-rose-700' : 'text-amber-800'">{{ { supported: '资料支持（与资料一致）', contradicted: '与资料矛盾（可能有误）', insufficient: '证据不足（不能判对错）' }[check.verdict] }}</strong>
                    <p class="mt-2 text-sm text-ink-500">{{ check.scope === 'article' ? '文章原文' : '生成回答' }}</p><p class="mt-1">{{ check.claim }}</p>
                    <p class="mt-2">{{ check.reason }}</p>
                    <blockquote v-if="check.quote" class="mt-3 border-l-2 border-brand-300 pl-3">证据原句：{{ check.quote }}</blockquote>
                    <a v-if="card.result.web_evidence?.find(e => e.evidence_id === check.evidence_id)" :href="card.result.web_evidence.find(e => e.evidence_id === check.evidence_id)!.url" target="_blank" rel="noopener noreferrer" class="mt-2 inline-block text-brand-700 underline">{{ check.evidence_id }} · {{ card.result.web_evidence.find(e => e.evidence_id === check.evidence_id)!.title }} ↗</a>
                    <p v-if="check.correction" class="mt-3 font-medium">建议更正：{{ check.correction }}</p>
                  </article>
                </details>
                <details v-if="card.result.verification && card.result.verification.verification_notes.length && !card.needsReview" class="guide-disclosure mt-3">
                  <summary><span>本地素材核查 <small>{{ card.result.verification.verification_notes.length }} 条</small></span><svg aria-hidden="true" viewBox="0 0 20 20" class="guide-chevron"><path d="m5 7.5 5 5 5-5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" /></svg></summary>
                  <div class="mt-3 space-y-2">
                    <article v-for="(note, noteIndex) in card.result.verification.verification_notes" :key="noteIndex" class="guide-note">
                      <p class="text-sm font-semibold" :class="note.status === 'verified' ? 'text-emerald-800' : note.status === 'partial' ? 'text-amber-800' : 'text-slate-700'">{{ statusLabels[note.status] }}</p>
                      <p v-if="note.claim" class="mt-1 text-sm text-ink-800">{{ note.claim }}</p>
                      <p class="mt-1 text-sm leading-6 text-ink-600">{{ note.message }}</p>
                    </article>
                  </div>
                </details>

                <details v-if="card.result.web_evidence?.length || card.result.web_warning" class="guide-disclosure mt-3" open>
                  <summary>联网检索参考 {{ card.result.web_evidence?.length || 0 }}</summary>
                  <p class="mt-3 text-sm text-ink-600">相关结果均列于此，不要求与回答逐字匹配。简短大意取自检索片段，供阅读参考。</p>
                  <p v-if="card.result.web_warning" role="status" class="mt-3 text-amber-800">{{ card.result.web_warning }}</p>
                  <article v-for="item in card.result.web_evidence" :key="item.url" class="guide-evidence mt-3">
                    <a :href="item.url" target="_blank" rel="noopener noreferrer" class="text-brand-700 underline">{{ item.evidence_id }} · {{ item.title }} ↗</a>
                    <p class="mt-2 text-sm text-ink-500">网页搜索摘要 · {{ item.cited ? '已被回答引用' : '检索结果，回答未引用' }} · {{ new Date(item.retrieved_at).toLocaleString() }}</p>
                    <p class="mt-2 leading-7"><strong>简短大意：</strong>{{ referenceSummary(item.excerpt) }}</p>
                    <details class="mt-3"><summary class="cursor-pointer text-brand-700">查看检索内容</summary><p class="mt-2 whitespace-pre-wrap break-words">{{ item.excerpt }}</p></details>
                  </article>
                </details>
                <details class="guide-disclosure mt-3">
                  <summary><span>参考资料 <small>{{ card.result.evidence.length }}</small></span><svg aria-hidden="true" viewBox="0 0 20 20" class="guide-chevron"><path d="m5 7.5 5 5 5-5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" /></svg></summary>
                  <div class="mt-4 space-y-3">
                    <p v-if="!card.result.evidence.length" class="text-sm text-ink-500">{{ researchReason(card.result) }}</p>
                    <article v-for="item in card.result.evidence" :key="item.chunk_id" class="guide-evidence">
                      <div class="flex flex-wrap items-center justify-between gap-2">
                        <p class="text-sm font-semibold text-ink-900">
                          {{ item.evidence_id }} · {{ item.title }}<span v-if="item.page_number"> · 第 {{ item.page_number }} 页</span>
                        </p>
                        <button v-if="sources.find(source => source.id === item.source_id)" type="button" class="guide-inline-action" @click="previewSource(item.source_id)">
                          查看素材原文 <svg aria-hidden="true" viewBox="0 0 16 16" class="h-3.5 w-3.5"><path d="M3 8h9m-4-4 4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /></svg>
                        </button>
                      </div>
                      <p v-if="item.origin === 'image_analysis'" class="mt-2 text-xs text-amber-800">图片自动解析内容，请对照原图</p>
                      <p class="mt-2 leading-7"><strong>简短大意：</strong>{{ referenceSummary(item.excerpt) }}</p>
                      <details class="mt-3"><summary class="cursor-pointer text-brand-700">查看检索内容</summary><blockquote class="mt-2 whitespace-pre-wrap break-words border-l-2 border-brand-300 pl-3 text-sm leading-6 text-ink-700">{{ item.excerpt }}</blockquote></details>
                    </article>
                  </div>
                </details>
              </article>
            </div>
            </div>
          </div>
        </Transition>
      </section>
    </div>
    <SourcePreview v-if="sourcePreview" :key="sourcePreview.id" :source="sourcePreview" @close="sourcePreview = undefined" />
    <SaveWorkDialog v-if="saveOpen && cards.length" :payload="{ title: savedTitle || (works.find(work => work.id === workId)?.title || '互动知识') + ' · 导读', content: exportText(), kind: 'guide', data: guideSnapshot, project_id: savedProjectId }" :work-id="savedWorkId" @saved="savedGuide" @cancel="saveOpen = false" />
  </div>
</template>

<style scoped>
.guide-research-notice { padding:1rem; border-left:3px solid #95ad79; background:#f1f5eb; color:#456044; line-height:1.8; }
.guide-status.is-reading { color:#365d4b; background:#edf4ed; border-color:#c4d8c8; }
.field {
  @apply block w-full min-w-0 rounded-xl border border-ink-200 bg-white px-3 py-2.5 text-sm text-ink-800 transition placeholder:text-ink-400 focus:border-brand-400;
}
.guide-scope {
  @apply flex min-h-[5.25rem] cursor-pointer flex-col justify-center rounded-xl border border-ink-200 bg-white px-3 py-2.5 transition duration-150 hover:border-brand-300 hover:bg-brand-50/40;
}
.guide-scope.is-selected {
  @apply border-brand-500 bg-brand-50/70 shadow-[inset_0_0_0_1px_rgba(47,145,125,0.18)];
}
.guide-scope:focus-within { @apply ring-2 ring-brand-400 ring-offset-2; }
.guide-scope-title { @apply text-sm font-semibold text-ink-800; }
.guide-scope-caption { @apply mt-0.5 text-xs leading-relaxed text-ink-500; }
.guide-source-list {
  @apply max-h-52 overflow-y-auto rounded-xl border border-ink-200 bg-ink-50/70 p-1.5;
}
.guide-source-row {
  @apply flex cursor-pointer items-center gap-3 rounded-lg px-3 py-2.5 text-sm text-ink-700 transition hover:bg-white;
}
.guide-source-row input { @apply h-4 w-4 accent-brand-700; }
.guide-expand-enter-active,
.guide-expand-leave-active { transition: opacity 160ms ease, transform 160ms ease; }
.guide-expand-enter-from,
.guide-expand-leave-to { opacity: 0; transform: translateY(-4px); }
.guide-empty {
  @apply flex min-h-[25rem] flex-col items-center justify-center px-6 py-12 text-center;
}
.guide-empty-mark {
  @apply grid h-14 w-14 place-items-center rounded-2xl border border-brand-200 bg-brand-50 text-brand-700;
}
.guide-indeterminate {
  @apply relative block h-1 w-40 overflow-hidden rounded-full bg-brand-100;
}
.guide-indeterminate > span {
  @apply absolute inset-y-0 w-1/3 rounded-full bg-brand-500;
  animation: guide-indeterminate 1.4s ease-in-out infinite;
}
.guide-results-head {
  @apply flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-ink-200/80 bg-white px-5 py-4 shadow-panel sm:px-6;
}
.guide-summary {
  @apply grid grid-cols-3 overflow-hidden rounded-2xl border border-brand-100 bg-brand-50/70;
}
.guide-summary > div {
  @apply flex min-w-0 items-baseline justify-center gap-2 px-2 py-3 text-center sm:py-4;
}
.guide-summary > div + div { @apply border-l border-brand-100; }
.guide-summary strong { @apply text-xl font-semibold tracking-tight text-ink-950 sm:text-2xl; }
.guide-summary span { @apply text-xs leading-5 text-ink-600 sm:text-sm; }
.guide-question-nav {
  @apply rounded-2xl border border-ink-200/80 bg-white px-4 py-3 shadow-panel sm:px-5;
}
.guide-question-label { @apply mb-2 text-xs font-semibold tracking-wide text-ink-500; }
.guide-question-link {
  @apply flex max-w-[18rem] shrink-0 items-center gap-2 rounded-xl border border-ink-200 bg-white px-3 py-2 text-left text-xs text-ink-700 transition hover:border-brand-300 hover:bg-brand-50/50;
}
.guide-question-link span {
  @apply grid h-6 w-6 shrink-0 place-items-center rounded-lg bg-ink-50 text-xs font-semibold text-ink-500;
}
.guide-question-link.is-active { @apply border-brand-400 bg-brand-50 text-brand-900; }
.guide-question-link.is-active span { @apply bg-brand-700 text-white; }
.guide-result-card {
  @apply scroll-mt-6 transition duration-200 hover:border-brand-200 hover:shadow-float;
}
.guide-card-number {
  @apply grid h-9 w-9 shrink-0 place-items-center rounded-xl bg-brand-50 text-sm font-semibold text-brand-800;
}
.guide-status {
  @apply inline-flex items-center rounded-full border border-brand-100 bg-brand-50 px-3 py-1 text-xs font-semibold text-brand-800;
}
.guide-status.is-partial,
.guide-status.is-review { @apply border-amber-200 bg-amber-50 text-amber-900; }
.guide-status.is-not_verified,
.guide-status.is-failed { @apply border-rose-200 bg-rose-50 text-rose-800; }
.guide-paragraph {
  @apply rounded-2xl border-l-4 border-brand-400 bg-brand-50/75 px-4 py-3.5 sm:px-5;
}
.guide-paragraph > div > p { @apply text-xs font-semibold text-brand-800; }
.guide-inline-action { @apply inline-flex items-center gap-1 text-xs font-semibold text-brand-800 transition hover:text-brand-600; }
.guide-short-answer {
  @apply border-l-2 border-brand-500 pl-4 text-base font-semibold leading-7 text-ink-900 sm:text-lg;
}
.guide-failure { @apply rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm leading-6 text-rose-800; }
.guide-disclosure {
  @apply overflow-hidden rounded-xl border border-ink-200 bg-white;
}
.guide-disclosure > summary {
  @apply flex cursor-pointer list-none items-center justify-between gap-3 px-4 py-3 text-sm font-semibold text-ink-800 transition hover:bg-ink-50/80;
}
.guide-disclosure > summary::-webkit-details-marker { display: none; }
.guide-disclosure > summary small { @apply ml-1.5 rounded-full bg-ink-100 px-2 py-0.5 text-xs font-medium text-ink-600; }
.guide-chevron { @apply h-5 w-5 shrink-0 text-ink-400 transition-transform duration-150; }
.guide-disclosure[open] .guide-chevron { transform: rotate(180deg); }
.guide-disclosure > :not(summary) { @apply mx-4 mb-4; }
.guide-note { @apply rounded-xl border border-ink-100 bg-ink-50/60 p-3; }
.guide-evidence { @apply rounded-xl border border-ink-200 bg-ink-50/50 p-4 transition hover:border-brand-200 hover:bg-white; }
.guide-state-enter-active,
.guide-state-leave-active { transition: opacity 140ms ease, transform 140ms ease; }
.guide-state-enter-from { opacity: 0; transform: translateY(6px); }
.guide-state-leave-to { opacity: 0; transform: translateY(-4px); }
.guide-card-enter-active,
.guide-card-leave-active,
.guide-card-move { transition: opacity 220ms ease, transform 220ms ease; }
.guide-card-enter-from,
.guide-card-leave-to { opacity: 0; transform: translateY(10px); }
@keyframes guide-indeterminate {
  0% { left: -34%; }
  100% { left: 100%; }
}

.guide-heading { display:flex; align-items:center; justify-content:space-between; gap:1.5rem; padding:1rem 0 1.75rem; border-bottom:1px solid #cddbc3; }
.guide-eyeline,.guide-section-number { margin:0 0 0.5rem; color:#81966f; font-size:1rem; letter-spacing:0.04em; }
.guide-heading h2 { font-family:'Songti SC',SimSun,serif; font-size:clamp(2rem,3.2vw,2.8rem); color:#2d4524; line-height:1.4; }
.guide-heading-description { margin-top:0.65rem; color:#78886d; font-size:1.1875rem; line-height:1.8; }
.guide-heading-mark { display:grid; place-items:center; width:4.5rem; height:4.5rem; flex-shrink:0; border:1px solid #c8d7ba; border-radius:50%; color:#819b68; background:#eff5e8; }
.guide-brief { border-color:#cfddc3; background:#fcfdf9; }
.guide-brief > div:first-child { padding-bottom:1.1rem; border-bottom:1px solid #dde6d4; }
.guide-brief .field { border-color:#c7d5bb; border-radius:0.5rem; line-height:1.65; }
.guide-work-note { display:flex; align-items:center; gap:0.5rem; padding:0.65rem; background:#eef5e6; border-radius:0.4rem; color:#748962; font-size:1rem; }
.guide-scope { position:relative; padding-right:2.25rem; border-color:#d3dfc7; border-radius:0.5rem; }
.guide-scope::after { content:''; position:absolute; right:0.8rem; top:1rem; width:0.85rem; height:0.85rem; border:1px solid #a1b68b; border-radius:50%; }
.guide-scope.is-selected { border-color:#87a667; background:#eef5e6; box-shadow:inset 3px 0 #87a667; }
.guide-scope.is-selected::after { border:4px solid #78985c; background:white; }
.guide-scope-caption { color:#7a8c6b; line-height:1.7; }
.guide-results-head { border-color:#d3dfc6; border-radius:0.6rem; box-shadow:none; }
.guide-summary { background:#f1f6eb; border-color:#d2dfc2; border-radius:0.6rem; }
.guide-summary > div + div { border-color:#d2dfc2; }
.guide-result-card { border-color:#d5dfcb; border-top:3px solid #a4b98e; border-radius:0.35rem 0.35rem 0.8rem 0.8rem; }
.guide-card-number { border-radius:50%; background:#eaf1df; color:#67814c; font-family:Georgia,serif; font-size:1.3rem; font-style:italic; }
.guide-question-nav { border-color:#d4dfc9; border-radius:0.6rem; box-shadow:none; }
.guide-question-link { border-radius:0.4rem; }
.guide-question-link.is-active { background:#eff5e7; border-color:#9fb987; color:#3d6028; }
.guide-paragraph { background:#f4f7ee; border-color:#a7bc8f; border-radius:0.5rem; }
.guide-disclosure { border-color:#dbe3d2; border-radius:0.5rem; }
.guide-disclosure > summary:hover { background:#f2f6ec; }
.guide-evidence { border-color:#d7e1cd; background:#f8faf5; border-radius:0.5rem; }
.guide-empty { background:#f8faf4; border-color:#d5e1c9; }
@media(max-width:640px) { .guide-heading-mark { display:none; } }
</style>

<style scoped>
.reading-deck { perspective:1600px; position:relative; padding:0 0.4rem 0.6rem; }
.deck-controls { display:flex; align-items:center; justify-content:space-between; gap:0.8rem; padding:0.8rem 0 1.2rem; }
.deck-controls > span { color:#54704c; font-size:1.05rem; }
.reading-deck .guide-result-card { min-height:30rem; border-radius:1rem; border-top:5px solid #8da478; box-shadow:5px 6px 0 #dce6d3,10px 12px 0 #edf2e8,0 12px 36px #24442a12; transform-origin:left center; background:#fffef9; }
.deck-turn-enter-active,.deck-turn-leave-active { transition:transform 230ms ease,opacity 230ms ease; }
.deck-turn-enter-from { transform:rotateY(-12deg) translateX(24px); opacity:0; }
.deck-turn-leave-to { transform:rotateY(12deg) translateX(-24px); opacity:0; }
@media(prefers-reduced-motion:reduce) { .deck-turn-enter-active,.deck-turn-leave-active { transition:none; } }
@media(max-width:600px) { .deck-controls { flex-wrap:wrap; } .deck-controls > span { font-size:1rem; } }
</style>

<style scoped>
.deck-pages > .guide-result-card { animation:card-reveal 250ms ease both; }
@keyframes card-reveal { from { opacity:0; transform:perspective(1200px) rotateY(-7deg) translateX(12px); } to { opacity:1; transform:none; } }
@media(prefers-reduced-motion:reduce) { .deck-pages > .guide-result-card { animation:none; } }
</style>
