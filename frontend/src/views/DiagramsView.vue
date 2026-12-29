<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import AppIcon from '@/components/AppIcon.vue'
import { api, ApiError, type Source } from '@/api/client'
import { worksApi, type Work } from '@/api/works'
import { generateDiagram, type Diagram, type DiagramInput } from '@/api/diagrams'
import DiagramEditor from '@/components/DiagramEditor.vue'
import DiagramPreview from '@/components/DiagramPreview.vue'
import SourcePreview from '@/components/SourcePreview.vue'
import { useAuthStore } from '@/stores/auth'
import DraftStatus from '@/components/DraftStatus.vue'
import { useLocalRecovery } from '@/composables/useLocalRecovery'
import { rememberEditing } from '@/utils/editingHistory'
import SaveWorkDialog from '@/components/SaveWorkDialog.vue'
import SharedMaterialPicker from '@/components/SharedMaterialPicker.vue'
import { useUnsavedWork } from '@/composables/useUnsavedWork'

const route = useRoute()
const kind = ref<DiagramInput['input_type']>('work')
const jointIds = ref<string[]>([])
function selectMaterials(ids: string[]) {
 jointIds.value = ids
 selected.value = ids[0] ?? ''
 kind.value = sources.value.some(item => item.id === selected.value) ? 'source' : 'shared'
}
const template = ref<DiagramInput['template']>('auto')
const focus = ref('')
const sharedCategory = ref('')
const selected = ref('')
const works = ref<Work[]>([])
const sources = ref<Source[]>([])
const diagram = ref<Diagram>()
const original = ref<Source>()
const loading = ref(false)
const pending = ref(false)
const error = ref('')
const savedWorkId = ref<string>()
const projectId = ref<string | null>(null)
const savedSnapshot = ref('')
const activeNode = ref(Number(route.query.nodeIndex) || 0)
const saveMessage = ref('')
const dirty = computed(() => !!diagram.value && JSON.stringify(diagram.value) !== savedSnapshot.value)
const { open: saveOpen, leaving, finish } = useUnsavedWork(() => dirty.value)
const savePayload = computed(() => ({ title: diagram.value?.title || '未命名图解', content: diagram.value?.nodes.map(n => [n.heading, n.time, n.text].filter(Boolean).join(' ')).join('\n') || '', kind: 'diagram' as const, data: diagram.value, project_id: projectId.value }))
function saved(result: Work) {
  savedWorkId.value = result.id
  projectId.value = result.project_id ?? null
  diagram.value = result.data as Diagram
  savedSnapshot.value = JSON.stringify(diagram.value)
  saveMessage.value = '图解已保存到作品，可从作品库继续编辑。'
  localDraft.archived()
  finish(true)
}
const source = computed(() => sources.value.find(s => s.id === selected.value))
const work = computed(() => works.value.find(w => w.id === selected.value))
const ready = (s: Source) => s.status === 'ready' && s.kind === 'fact'
const canSubmit = computed(() => kind.value === 'shared' ? !!selected.value : kind.value === 'work' ? !!work.value : source.value && ready(source.value))
const status = { pending: '等待索引', processing: '索引中', failed: '索引失败', deleting: '删除中', deleted: '已删除', ready: '已索引' }
let loadId = 0
let generationId = 0
function cancelGeneration() {
  generationId++
  controller?.abort()
  pending.value = false
}
watch([kind, selected, jointIds], cancelGeneration, { flush: 'sync' })
let controller: AbortController | undefined

function reset() {
  loadId++
  cancelGeneration()
  works.value = []
  sources.value = []
  original.value = undefined
  diagram.value = undefined
  savedWorkId.value = undefined
  savedSnapshot.value = ''
  finish(false)
  selected.value = focus.value = error.value = ''
}
const ownerId = useAuthStore().user?.id || ''
const localDraft = useLocalRecovery(`diagram:${route.query.savedWorkId || route.query.workId || route.query.sourceId || 'new'}`, () => {
  if (!diagram.value) return null
  rememberEditing(ownerId, savedWorkId.value, activeNode.value, `节点 ${activeNode.value + 1}`)
  return { diagram: diagram.value, savedWorkId: savedWorkId.value, projectId: projectId.value, nodeIndex: activeNode.value }
}, async value => {
  if (!value.diagram?.nodes?.length || !Array.isArray(value.diagram.evidence)) throw new Error('invalid draft')
  diagram.value = value.diagram
  savedWorkId.value = value.savedWorkId
  projectId.value = value.projectId
  activeNode.value = value.nodeIndex || 0
  await nextTick()
  document.querySelectorAll<HTMLElement>('.diagram-node')[activeNode.value]?.scrollIntoView?.({ block: 'center' })
}, () => !loading.value && !pending.value)
const unsubscribe = useAuthStore().onPrivateReset(reset)
onBeforeUnmount(() => { localDraft.flush(); unsubscribe(); reset() })

async function load(type: DiagramInput['input_type'], id = '') {
  const version = ++loadId
  cancelGeneration()
  original.value = undefined
  kind.value = type
  loading.value = true
  selected.value = error.value = ''; jointIds.value = []
  try {
    if (type === 'work') {
      const rows = await worksApi.list()
      if (version !== loadId) return
      // The shared list returns the latest 200 works. A deep link may target an older one.
      if (id && !rows.some(w => w.id === id)) {
        const older = await worksApi.get(encodeURIComponent(id))
        if (version !== loadId) return
        rows.unshift(older)
      }
      works.value = rows
    } else if (type === 'source') {
      const rows: Source[] = []
      for (;;) {
        const page = await api.listSources(50, rows.length)
        if (version !== loadId) return
        rows.push(...page)
        if (page.length < 50) break
      }
      sources.value = rows
    }
    selected.value = id
    jointIds.value = type === 'work' || !id ? [] : [id]
    if (id && !canSubmit.value) error.value = '预选内容不可用，请重新选择'
  } catch (e) {
    if (version === loadId) error.value = e instanceof ApiError ? e.message : '来源加载失败，请刷新重试'
  } finally {
    if (version === loadId) loading.value = false
  }
}

async function loadSaved(id: string) {
  const version = ++loadId
  cancelGeneration()
  loading.value = true
  error.value = ''
  diagram.value = undefined
  try {
    const result = await worksApi.get(id)
    if (version !== loadId) return
    if (result.kind !== 'diagram' || !result.data) throw new Error('这份作品不是知识图解。')
    diagram.value = result.data as Diagram
    savedWorkId.value = result.id
    projectId.value = result.project_id ?? null
    savedSnapshot.value = JSON.stringify(diagram.value)
    await nextTick()
    document.querySelectorAll<HTMLElement>('.diagram-node')[activeNode.value]?.scrollIntoView?.({ block: 'center' })
  } catch (e) { if (version === loadId) error.value = e instanceof Error ? e.message : '图解读取失败' }
  finally { if (version === loadId) loading.value = false }
}
watch(() => route.query, q => {
  if (typeof q.savedWorkId === 'string') { void loadSaved(q.savedWorkId); return }
  if (typeof q.sourceId === 'string') load('source', q.sourceId)
  else load('work', typeof q.workId === 'string' ? q.workId : '')
}, { immediate: true })

async function submit() {
  if (pending.value || !canSubmit.value) return
  if (diagram.value && !window.confirm('生成成功后将替换当前图解，继续吗？')) return
  pending.value = true
  error.value = ''
  const requestController = new AbortController()
  controller = requestController
  const version = ++generationId
  try {
    const result = await generateDiagram({
      additional_inputs: kind.value === 'work' ? [] : jointIds.value.slice(1).map(id => ({ input_type: sources.value.some(item => item.id === id) ? 'source' as const : 'shared' as const, input_id: id })),
      input_type: kind.value, input_id: selected.value, template: template.value, focus: focus.value.trim(),
      shared_categories: sharedCategory.value ? [sharedCategory.value] : null,
    }, requestController.signal)
    if (!requestController.signal.aborted && version === generationId) {
      diagram.value = result
      savedWorkId.value = undefined
      savedSnapshot.value = ''
      projectId.value = work.value?.project_id ?? (typeof route.query.projectId === 'string' ? route.query.projectId : null)
      saveMessage.value = ''
    }
  } catch (e) {
    if (!requestController.signal.aborted && version === generationId) error.value = (e instanceof ApiError ? e.message : '生成失败，请稍后重试') + (diagram.value ? ' 当前保留的是上次成功生成的图解。' : '')
  } finally {
    if (version === generationId) pending.value = false
  }
}
</script>

<template>
  <div class="space-y-5">
    <DraftStatus :state="localDraft.state.value" :at="localDraft.savedAt.value" :recovery="localDraft.hasRecovery.value" @recover="localDraft.recover" @discard="localDraft.discard" />
    <header class="diagram-heading">
      <h2 class="page-main-title">知识图解</h2>
      <p class="panel-caption">从一份内容提取步骤或事件，保存到创作项目，或导出图片。</p>
      <div v-if="diagram" class="mt-4 flex flex-wrap items-center gap-3"><button type="button" class="btn-primary" @click="saveOpen = true">{{ savedWorkId ? '保存修改' : '保存到作品' }}</button><span role="status" class="text-brand-700">{{ dirty ? '有未保存的图解' : saveMessage || '已保存' }}</span></div>
    </header>
    <div class="grid items-start gap-5 xl:grid-cols-[300px_minmax(0,1fr)]">
      <form class="diagram-brief panel p-5" @submit.prevent="submit">
        <fieldset class="space-y-5 text-sm" :disabled="pending">
          <div class="flex items-center justify-between">
            <h3 class="panel-heading">选择来源</h3>
            <button type="button" class="text-brand-700" @click="load(kind, selected)">刷新</button>
          </div>
          <div class="diagram-source-tabs flex gap-4"><label><input type="radio" name="kind" :checked="kind === 'work'" @change="load('work')" /> 作品库</label><label><input type="radio" name="kind" :checked="kind !== 'work'" @change="load('source')" /> 素材库</label></div>
          <SharedMaterialPicker v-if="kind !== 'work'" :personal="sources" :model-value="jointIds" :max-selection="8" :disabled="pending" @update:model-value="selectMaterials" />
          <select v-else v-model="selected" aria-label="输入来源" class="w-full rounded-lg border bg-white p-2"
            :disabled="loading" @change="error = ''">
            <option value="">{{ loading ? '加载中…' : '请选择一份内容' }}</option>
            <template v-if="kind === 'work'">
              <option v-for="w in works" :key="w.id" :value="w.id">{{ w.title }}</option>
            </template>
            <template v-else>
              <option v-for="s in sources" :key="s.id" :value="s.id" :disabled="!ready(s)">
                {{ s.title }} · {{ s.kind === 'style' ? '风格素材不可用' : status[s.status] }}
              </option>
            </template>
          </select>
          <div v-if="kind === 'work' && !loading && !(kind === 'work' ? works : sources).length" class="diagram-source-empty"><p>暂无内容，请先保存作品或上传素材。</p><RouterLink :to="{ name: kind === 'work' ? 'creation' : 'library' }">{{ kind === 'work' ? '去写一篇文章' : '去添加素材' }} →</RouterLink></div>
          <button v-if="source" type="button" class="text-brand-700" @click="original = source">查看原始素材</button>
          <div class="diagram-template-options flex gap-2">
            <button v-for="t in (['auto', 'flowchart', 'timeline', 'outline'] as const)" :key="t" type="button"
              class="flex-1" :class="template === t ? 'btn-primary' : 'btn-secondary'"
              :aria-pressed="template === t" :aria-label="({ auto: '自动判断', flowchart: '流程图', timeline: '时间线', outline: '内容脉络' }[t])" @click="template = t"><AppIcon v-if="t === 'flowchart'" name="diagram" class="h-6 w-6" /><svg v-else aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" class="h-6 w-6"><path d="M4 12h16M6 7v10M12 5v14M18 7v10" /></svg><strong>{{ ({ auto: '自动判断', flowchart: '流程图', timeline: '时间线', outline: '内容脉络' }[t]) }}</strong><span>{{ ({ auto: '由模型选择合适结构', flowchart: '梳理步骤与先后关系', timeline: '按事件的时间排列', outline: '提炼观点与知识要点' }[t]) }}</span></button>
          </div>

          <label class="block">重点说明（可选）
            <textarea v-model="focus" class="mt-2 w-full rounded-lg border p-2" rows="3" maxlength="200" placeholder="例如：只关注项目里程碑" />
          </label>
          <p v-if="canSubmit" class="break-words rounded-lg bg-brand-50 p-3 leading-6 text-brand-800">
            {{ kind !== 'work' && jointIds.length > 1 ? `联合分析 ${jointIds.length} 份素材` : kind === 'shared' ? '已选择共享素材' : work?.title || source?.title }} · {{ source && focus.trim().length >= 2 ? '优先取前 10 条关键词命中，无匹配按原文顺序' : '按原文顺序' }}。最多发送 100 段、12,000 字符及重点说明至模型。
          </p>
          <button class="btn-primary w-full" :disabled="!canSubmit || loading || pending">{{ pending ? '生成中…' : '生成图解' }}</button>
          <p v-if="error" role="alert" class="text-rose-700">{{ error }}</p>
        </fieldset>
      </form>
      <div v-if="diagram" class="diagram-workspace min-w-0">
        <p class="diagram-provenance">当前图解来源：{{ diagram.source_title }}<span v-if="diagram.input_type !== kind || diagram.input_id !== selected"> · 来源选择已变化，当前预览保留上一份图解，请重新生成。</span></p>
        <DiagramPreview :diagram="diagram" />
        <details class="diagram-node-tools panel p-4"><summary class="cursor-pointer text-brand-700">节点排序与证据（可选）</summary>
        <DiagramEditor @focusin="activeNode = Math.max(0, Array.from($el.querySelectorAll('.diagram-node')).indexOf(($event.target as HTMLElement).closest('.diagram-node')))" :diagram="diagram" :key="diagram.input_id" />
        </details>
      </div>
      <section v-else class="diagram-empty panel">
        <div class="diagram-template-sketch" :class="{ 'is-timeline': template === 'timeline', 'is-pending': pending }" aria-hidden="true"><span></span><i></i><span></span><i></i><span></span></div><p class="diagram-eyeline">{{ pending ? '正在整理原文与证据' : '从文字，到图解' }}</p><h3>{{ pending ? '图解正在准备中…' : '让步骤和事件，一眼看清。' }}</h3><p>选择文章或素材，先生成{{ ({ auto: '适合文章的图解', flowchart: '流程图', timeline: '时间线', outline: '内容脉络' }[template]) }}。<br />拖动节点整理顺序，再回查依据、导出成图。</p><div class="drag-explainer"><span aria-hidden="true">⠿</span>生成后，拖住节点手柄调整顺序；也可用上下键。</div><div class="diagram-empty-steps"><span>01 / 选择内容</span><span>02 / 整理节点</span><span>03 / 核对并导出</span></div>
      </section>
    </div>
    <SourcePreview v-if="original" :source="original" @close="original = undefined" />
    <SaveWorkDialog v-if="saveOpen && diagram" :payload="savePayload" :work-id="savedWorkId" :leaving="leaving" @saved="saved" @cancel="finish(false)" @discard="localDraft.discard(); finish(true)" />
  </div>
</template>

<style scoped>
.diagram-heading { padding:1rem 0 1.5rem; border-bottom:1px solid #cfddc6; }
.diagram-eyeline { color:#7d946d; font-size:1rem; margin-bottom:0.65rem; }
.diagram-heading h2 { font-family:'Songti SC',SimSun,serif; font-size:2.8rem; color:#30472a; }
.diagram-brief { border-color:#d1dfc8; background:#fcfdf9; }
.diagram-empty { min-height:30rem; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:1rem; text-align:center; padding:clamp(1rem,3vw,3rem); background:#f1f6eb; border-color:#d0dfc2; color:#7b946b; }
.diagram-empty h3 { font-family:'Songti SC',SimSun,serif; font-size:clamp(1.8rem,3vw,2.5rem); color:#3a542e; }
.diagram-empty > p:not(.diagram-eyeline) { color:#788b69; font-size:1.125rem; line-height:1.85; }
.diagram-empty-steps { display:flex; flex-wrap:wrap; justify-content:center; gap:1rem; border-top:1px solid #d3dfc6; padding-top:1.5rem; margin-top:0.5rem; font-size:1rem; }
.diagram-provenance { border-left:3px solid #9eb98a; padding:0.65rem 1rem; background:#f2f7ec; color:#617b4f; font-size:1.0625rem; overflow-wrap:anywhere; }

.diagram-source-tabs { display:grid; grid-template-columns:1fr 1fr; gap:0.5rem; }
.diagram-source-tabs label { display:flex; align-items:center; justify-content:center; gap:0.5rem; padding:0.7rem 0.5rem; border:1px solid #d3dfc9; border-radius:0.5rem; background:#fff; cursor:pointer; }
.diagram-source-tabs label:has(input:checked) { border-color:#91ad78; background:#eaf2e0; color:#496633; }
.diagram-source-tabs input { accent-color:#678b4e; }
.diagram-template-options { display:grid; grid-template-columns:1fr 1fr; }
.diagram-template-options button { display:flex; flex-direction:column; justify-content:center; align-items:start; gap:0.5rem; padding:0.85rem 0.65rem; border:1px solid #b8cda4; border-radius:0.6rem; text-align:left; }
.diagram-template-options button strong { font-size:1.1875rem; font-weight:600; }
.diagram-template-options button span { font-size:1rem; line-height:1.7; font-weight:400; letter-spacing:0; }
.diagram-workspace { display:grid; gap:1.25rem; }
.diagram-provenance { grid-column:1/-1; }
.diagram-source-empty { padding:0.8rem; border-left:3px solid #c2d4ae; background:#f0f6e9; font-size:1.0625rem; color:#748969; line-height:1.75; }
.diagram-source-empty a { display:block; margin-top:0.5rem; color:#3e7243; text-decoration:underline; text-underline-offset:4px; }
.diagram-template-sketch { display:flex; align-items:center; justify-content:center; gap:0.6rem; width:min(100%,22rem); margin-bottom:1rem; }
.diagram-template-sketch span { width:4.5rem; height:3rem; border:1px solid #a5be8b; border-top:3px solid #91af70; border-radius:0.4rem; background:#fbfdf8; box-shadow:2px 3px #dee9d2; }
.diagram-template-sketch i { width:1.5rem; height:1px; background:#b0c493; }
.diagram-template-sketch.is-timeline span { width:1.8rem; height:1.8rem; border-radius:50%; border:3px solid #a5be8b; }
.diagram-template-sketch.is-timeline i { width:3rem; }
.diagram-template-sketch.is-pending span { animation:sketch-pulse 1s ease-in-out infinite alternate; }
.diagram-template-sketch.is-pending span:nth-of-type(2) { animation-delay:0.2s; }
.diagram-template-sketch.is-pending span:nth-of-type(3) { animation-delay:0.4s; }
.drag-explainer { display:flex; align-items:center; gap:0.6rem; padding:0.75rem 1rem; border:1px dashed #b4c99c; border-radius:0.5rem; color:#748965; font-size:1rem; }
.drag-explainer > span { font-size:1.5rem; }
@keyframes sketch-pulse { to { opacity:0.35; transform:translateY(-3px); } }
.diagram-workspace { grid-template-columns:minmax(0,1fr); }
</style>
