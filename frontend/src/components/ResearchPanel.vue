<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { request, type Source } from '@/api/client'
import ResearchResults from './ResearchResults.vue'
import SharedMaterialPicker from './SharedMaterialPicker.vue'

type Results = InstanceType<typeof ResearchResults>['$props']
const props = defineProps<{ materials: Source[] }>()
const ready = computed(() => props.materials.filter(s => s.kind === 'fact' && s.status === 'ready'))
const scope = ref('')
const sharedMode = ref<'all' | 'selected' | 'none'>('all')
const sharedCategory = ref('')
const selectedSharedIds = ref<string[]>([])
const query = ref('')
const mode = ref('keyword')
const draft = ref('')
const busy = ref(false)
const error = ref('')
const evidence = ref<Results['sources']>()
const verification = ref<Results['verification']>()

function reset() {
  evidence.value = undefined
  verification.value = undefined
  error.value = ''
}
watch([query, mode, scope, sharedMode, sharedCategory, selectedSharedIds], reset)
watch(ready, items => {
  if (scope.value && !items.some(s => s.id === scope.value)) scope.value = ''
})
watch(draft, () => { verification.value = undefined })

async function run(action: 'search' | 'verify') {
  if (busy.value) return
  if (action === 'search') reset()
  busy.value = true
  error.value = ''
  verification.value = undefined
  const selected = scope.value
  try {
    if (action === 'search') {
      const body = { query: query.value.trim(), mode: mode.value, limit: 5,
        source_ids: sharedMode.value === 'selected' ? selectedSharedIds.value.filter(id => props.materials.some(item => item.id === id)) : sharedMode.value === 'none' ? [] : null, include_shared: sharedMode.value !== 'none',
        shared_categories: sharedMode.value === 'all' && sharedCategory.value ? [sharedCategory.value] : null,
        shared_material_ids: sharedMode.value === 'selected' ? selectedSharedIds.value.filter(id => !props.materials.some(item => item.id === id)) : null }
      const result = await request<{ evidence: Results['sources'] }>('/sources/search',
        { method: 'POST', body: JSON.stringify(body) }, { private: true })
      if (selected === scope.value) evidence.value = result.evidence
    } else if (evidence.value?.length) {
      const body = { text: draft.value, source_ids: evidence.value.map(item => item.source_id), chunk_ids: evidence.value.map(item => item.chunk_id) }
      const result = await request<Results['verification']>('/sources/verify',
        { method: 'POST', body: JSON.stringify(body) }, { private: true })
      if (selected === scope.value) verification.value = result
    }
  } catch (e) {
    error.value = e instanceof Error ? e.message : '请求失败，请重试'
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <details class="panel p-5">
    <summary class="cursor-pointer font-semibold text-ink-950">检索资料与核查正文</summary>
    <label class="mt-4 block text-sm">参考素材范围<select v-model="sharedMode" class="field mt-2" :disabled="busy"><option value="all">全部可用素材</option><option value="selected">选择素材</option><option value="none">不使用素材</option></select></label>

    <SharedMaterialPicker :personal="materials" v-if="sharedMode === 'selected'" v-model="selectedSharedIds" :disabled="busy" />
    <fieldset :disabled="busy" class="mt-4 min-w-0 space-y-4 text-sm" :aria-busy="busy">
      <form class="flex flex-wrap gap-2" @submit.prevent="run('search')">
        <input v-model="query" required minlength="2" maxlength="1000" aria-label="检索主题"
               placeholder="输入主题或关键词" class="min-w-0 flex-1 rounded border p-2" />

        <select v-model="mode" aria-label="检索方式" class="rounded border p-2">
          <option value="keyword">关键词</option>
          <option value="semantic">语义检索</option>
        </select>
        <button class="btn-primary px-4" :disabled="query.trim().length < 2">检索</button>
      </form>
      <div v-if="evidence?.length" class="space-y-2">
        <label class="block">待核查正文
          <textarea v-model="draft" rows="4" maxlength="30000" class="mt-2 w-full rounded border p-3"
                    placeholder="粘贴正文，或输入要核查的句子"></textarea>
        </label>
        <p class="text-ink-500">[1] 和 [E1] 均指下方第一条证据。重新检索后，请先核对引用顺序。</p>
        <button class="btn-primary px-4 py-2" :disabled="!draft.trim()" @click="run('verify')">核查正文</button>
      </div>
      <p v-if="busy" role="status">正在处理…</p>
      <p v-if="error" role="alert" class="text-rose-700">{{ error }}</p>
      <ResearchResults v-if="evidence" :sources="evidence" :verification="verification" />
    </fieldset>
  </details>
</template>
