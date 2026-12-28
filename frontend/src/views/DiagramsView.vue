<script setup lang="ts">
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import AppIcon from '@/components/AppIcon.vue'
import { api, ApiError, type Source } from '@/api/client'
import { worksApi, type Work } from '@/api/works'
import { generateDiagram, type Diagram, type DiagramInput } from '@/api/diagrams'
import DiagramEditor from '@/components/DiagramEditor.vue'
import DiagramPreview from '@/components/DiagramPreview.vue'
import SourcePreview from '@/components/SourcePreview.vue'
import { useAuthStore } from '@/stores/auth'

const route = useRoute()
const kind = ref<DiagramInput['input_type']>('work')
const template = ref<DiagramInput['template']>('flowchart')
const focus = ref('')
const selected = ref('')
const works = ref<Work[]>([])
const sources = ref<Source[]>([])
const diagram = ref<Diagram>()
const original = ref<Source>()
const loading = ref(false)
const pending = ref(false)
const error = ref('')
const source = computed(() => sources.value.find(s => s.id === selected.value))
const work = computed(() => works.value.find(w => w.id === selected.value))
const ready = (s: Source) => s.status === 'ready' && s.kind === 'fact'
const canSubmit = computed(() => kind.value === 'work' ? !!work.value : source.value && ready(source.value))
const status = { pending: '等待索引', processing: '索引中', failed: '索引失败', deleting: '删除中', deleted: '已删除', ready: '已索引' }
let loadId = 0
let generationId = 0
function cancelGeneration() {
  generationId++
  controller?.abort()
  pending.value = false
}
watch([kind, selected], cancelGeneration, { flush: 'sync' })
let controller: AbortController | undefined

function reset() {
  loadId++
  cancelGeneration()
  works.value = []
  sources.value = []
  original.value = undefined
  diagram.value = undefined
  selected.value = focus.value = error.value = ''
}
const unsubscribe = useAuthStore().onPrivateReset(reset)
onBeforeUnmount(() => { unsubscribe(); reset() })

async function load(type: DiagramInput['input_type'], id = '') {
  const version = ++loadId
  cancelGeneration()
  original.value = undefined
  kind.value = type
  loading.value = true
  selected.value = error.value = ''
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
    } else {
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
    if (id && !canSubmit.value) error.value = '预选内容不可用，请重新选择'
  } catch (e) {
    if (version === loadId) error.value = e instanceof ApiError ? e.message : '来源加载失败，请刷新重试'
  } finally {
    if (version === loadId) loading.value = false
  }
}

watch(() => route.query, q => {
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
      input_type: kind.value, input_id: selected.value, template: template.value, focus: focus.value.trim(),
    }, requestController.signal)
    if (!requestController.signal.aborted && version === generationId) diagram.value = result
  } catch (e) {
    if (!requestController.signal.aborted && version === generationId) error.value = e instanceof ApiError ? e.message : '生成失败，请稍后重试'
  } finally {
    if (version === generationId) pending.value = false
  }
}
</script>

<template>
  <div class="space-y-5">
    <header class="diagram-heading">
      <p class="diagram-eyeline">图解工作台 / 步骤与时间</p><h2 class="text-2xl font-semibold">知识图解</h2>
      <p class="panel-caption">从一份内容提取步骤或事件。修改只保留在本页，离开前请导出图片。</p>
    </header>
    <div class="grid items-start gap-5 xl:grid-cols-[300px_minmax(0,1fr)]">
      <form class="diagram-brief panel p-5" @submit.prevent="submit">
        <fieldset class="space-y-5 text-sm" :disabled="pending">
          <div class="flex items-center justify-between">
            <h3 class="panel-heading">选择来源</h3>
            <button type="button" class="text-brand-700" @click="load(kind, selected)">刷新</button>
          </div>
          <div class="flex gap-4">
            <label><input type="radio" name="kind" :checked="kind === 'work'" @change="load('work')" /> 作品库</label>
            <label><input type="radio" name="kind" :checked="kind === 'source'" @change="load('source')" /> 素材库</label>
          </div>
          <select v-model="selected" aria-label="输入来源" class="w-full rounded-lg border bg-white p-2"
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
          <p v-if="!loading && !(kind === 'work' ? works : sources).length" class="panel-caption">暂无内容，请先保存作品或上传素材。</p>
          <button v-if="source" type="button" class="text-brand-700" @click="original = source">查看原始素材</button>
          <div class="flex gap-2">
            <button v-for="t in (['flowchart', 'timeline'] as const)" :key="t" type="button"
              class="flex-1" :class="template === t ? 'btn-primary' : 'btn-secondary'"
              :aria-pressed="template === t" @click="template = t">{{ t === 'flowchart' ? '流程图' : '时间线' }}</button>
          </div>
          <label class="block">重点说明（可选）
            <textarea v-model="focus" class="mt-2 w-full rounded-lg border p-2" rows="3" maxlength="200" placeholder="例如：只关注项目里程碑" />
          </label>
          <p v-if="canSubmit" class="break-words rounded-lg bg-brand-50 p-3 leading-6 text-brand-800">
            {{ work?.title || source?.title }} · {{ source && focus.trim().length >= 2 ? '优先取前 10 条关键词命中，无匹配按原文顺序' : '按原文顺序' }}。最多发送 100 段、12,000 字符及重点说明至模型。
          </p>
          <button class="btn-primary w-full" :disabled="!canSubmit || loading || pending">{{ pending ? '生成中…' : '生成图解' }}</button>
          <p v-if="error" role="alert" class="text-rose-700">{{ error }}</p>
        </fieldset>
      </form>
      <div v-if="diagram" class="min-w-0 space-y-5">
        <p class="diagram-provenance">当前图解来源：{{ diagram.source_title }}<span v-if="diagram.input_type !== kind || diagram.input_id !== selected"> · 来源选择已变化，当前预览保留上一份图解，请重新生成。</span></p>
        <DiagramPreview :diagram="diagram" />
        <DiagramEditor :diagram="diagram" :key="diagram.input_id" />
      </div>
      <section v-else class="diagram-empty panel">
        <AppIcon name="diagram" class="h-12 w-12" /><p class="diagram-eyeline">{{ pending ? '正在整理原文与证据' : '从文字，到图解' }}</p><h3>{{ pending ? '图解正在准备中…' : '让步骤和事件，一眼看清。' }}</h3><p>选择已保存的文章或已索引素材，生成流程图或时间线。<br />再编辑节点、回查依据，导出成图。</p><div class="diagram-empty-steps"><span>01 / 选择内容</span><span>02 / 整理节点</span><span>03 / 核对并导出</span></div>
      </section>
    </div>
    <SourcePreview v-if="original" :source="original" @close="original = undefined" />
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
</style>
