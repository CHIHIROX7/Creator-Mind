<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { request, type Source } from '@/api/client'
const props = defineProps<{ modelValue: string[]; disabled?: boolean; single?: boolean; maxSelection?: number; personal?: Source[] }>()
const emit = defineEmits<{ 'update:modelValue': [value: string[]] }>()
interface Material { id: string; title: string; category: string; content: string; source_url: string; source_title?: string }
const items = ref<Material[]>([])
const query = ref('')
const origin = ref('')
const catalog = computed(() => [...(props.personal || []).filter(item => item.status === 'ready' && item.kind === 'fact').map(item => ({ id: item.id, title: item.title, category: '我的素材', content: item.filename, source_url: item.source_url || '', source_title: item.title })), ...items.value])
const category = ref('')
const loading = ref(false)
const error = ref('')
const originItems = computed(() => catalog.value.filter(item => !origin.value || (origin.value === 'personal' ? item.category === '我的素材' : item.category !== '我的素材')))
const categories = computed(() => [...new Set(originItems.value.map(item => item.category))])
watch(origin, () => { category.value = '' })
const originOptions = computed(() => [
 { value: '', label: '全部', count: catalog.value.length },
 { value: 'personal', label: '我的素材', count: catalog.value.filter(item => item.category === '我的素材').length },
 { value: 'shared', label: '共享素材', count: items.value.length },
])
const filtered = computed(() => catalog.value.filter(item => (!origin.value || (origin.value === 'personal' ? item.category === '我的素材' : item.category !== '我的素材')) && (!category.value || item.category === category.value) && (!query.value.trim() || query.value.trim().toLocaleLowerCase().split(/\s+/).every(term => (item.title + item.category + item.content + (item.source_title || '')).toLocaleLowerCase().includes(term)))))
async function load() { loading.value = true; error.value = ''; try { const result = await request<Material[]>('/shared-materials', {}, { private: true }); if (!Array.isArray(result)) throw new Error('素材列表格式无效'); items.value = result } catch { error.value = '共享素材加载失败，请重试' } finally { loading.value = false } }
function toggle(id: string) { if (props.disabled || (!props.modelValue.includes(id) && props.maxSelection && props.modelValue.length >= props.maxSelection)) return; emit('update:modelValue', props.modelValue.includes(id) ? props.modelValue.filter(value => value !== id) : props.single ? [id] : [...props.modelValue, id]) }
onMounted(load)
</script>
<template>
 <section class="shared-picker" aria-label="选择素材">
  <header><strong>素材库</strong><span>已选 {{ modelValue.length }} 条</span></header>
  <p v-if="!single">可跨来源多选，联合检索分析<span v-if="maxSelection">，最多 {{ maxSelection }} 份</span>。</p>
  <p>我的素材包含自己上传和从广场加入的资料，可与共享素材一同使用。</p>
  <label class="picker-search">搜索素材<input v-model="query" type="search" placeholder="搜索主题、概念或关键词" :disabled="disabled" /></label>
  <div class="picker-origin" role="group" aria-label="素材来源"><button v-for="option in originOptions" :key="option.value" type="button" :aria-pressed="origin === option.value" :disabled="disabled" @click="origin = option.value">{{ option.label }}<span>{{ option.count }}</span></button></div>
  <label class="picker-search">分类<select v-model="category" :disabled="disabled"><option value="">全部分类</option><option v-for="name in categories" :key="name">{{ name }}</option></select></label>
  <div v-if="modelValue.length" class="picker-selected"><button v-for="id in modelValue" :key="id" type="button" :disabled="disabled" @click="toggle(id)">{{ catalog.find(item => item.id === id)?.title || id }} ×</button></div>
  <p v-if="loading" role="status">正在更新素材列表…</p>
  <p v-else-if="error" role="alert">{{ error }} <button type="button" @click="load">重试</button></p>
  <template v-if="!loading"><small>{{ filtered.length }} 条匹配结果</small><div class="picker-results">
   <article v-for="item in filtered" :key="item.id" :class="{ selected: modelValue.includes(item.id) }"><label><input type="checkbox" :checked="modelValue.includes(item.id)" :disabled="disabled || (!modelValue.includes(item.id) && !!maxSelection && modelValue.length >= maxSelection)" @change="toggle(item.id)" /><span><b>{{ item.title }}</b><small>{{ item.category }}</small></span></label><details><summary>内容与来源</summary><p>{{ item.content }}</p><a v-if="item.source_url" :href="item.source_url" target="_blank" rel="noopener noreferrer">{{ item.source_title || '查看原始来源' }} ↗</a></details></article>
  </div><p v-if="!filtered.length">没有匹配素材，试试其他关键词或分类。</p></template>
  <button v-if="modelValue.length" class="picker-clear" type="button" :disabled="disabled" @click="emit('update:modelValue', [])">清空已选</button>
 </section>
</template>
<style scoped>
.shared-picker { display:grid; gap:.7rem; min-width:0; padding:1rem; border:1px solid #d4e0cd; border-radius:.7rem; background:#fafcf7; }
.shared-picker header { display:flex; justify-content:space-between; gap:.5rem; color:#35563f; }.shared-picker p { margin:0; color:#73846d; font-size:.85rem; line-height:1.7; }.shared-picker small,.shared-picker header span { color:#819077; font-size:.78rem; }.picker-search { display:grid; gap:.3rem; color:#526b49; font-size:.85rem; }.picker-search input,.picker-search select { min-width:0; width:100%; padding:.6rem; border:1px solid #d6e1cf; border-radius:.4rem; background:white; }.picker-results { display:grid; gap:.5rem; max-height:25rem; overflow-y:auto; }.picker-results article { padding:.7rem; border:1px solid #e1e8dc; border-radius:.5rem; background:white; }.picker-results article.selected { background:#eef5e8; border-color:#8ba575; }.picker-results label { display:flex; gap:.6rem; align-items:start; cursor:pointer; }.picker-results input { margin-top:.3rem; accent-color:#456e45; }.picker-results label span { display:grid; gap:.2rem; }.picker-results b { font-size:.88rem; color:#385136; }.picker-results details { padding-left:1.6rem; font-size:.8rem; }.picker-results summary { cursor:pointer; color:#6d855e; margin-top:.4rem; }.picker-results details p { margin:.5rem 0; white-space:pre-wrap; }.picker-results a { color:#426e4b; overflow-wrap:anywhere; text-decoration:underline; }.picker-selected { display:flex; flex-wrap:wrap; gap:.3rem; }.picker-selected button { padding:.25rem .5rem; border-radius:.4rem; background:#e6efde; color:#48683e; font-size:.78rem; }

.shared-picker { gap:.85rem; }
.shared-picker header { font-size:1.05rem; }
.shared-picker p,.shared-picker small,.shared-picker header span,.picker-search,.picker-results details,.picker-selected button { font-size:.9375rem; line-height:1.65; }
.picker-results b { font-size:1rem; line-height:1.6; }
.picker-search input,.picker-search select { min-height:44px; font-size:1rem; }
.picker-origin { display:flex; flex-wrap:wrap; gap:.4rem; padding:.3rem; border:1px solid #dce5d6; border-radius:.6rem; background:white; }
.picker-origin button { display:flex; align-items:center; justify-content:center; gap:.35rem; flex:1; padding:.6rem .4rem; border-radius:.4rem; color:#53694a; font-size:.9375rem; white-space:nowrap; }
.picker-origin button[aria-pressed="true"] { color:white; background:#284d3d; }
.picker-origin span { font-size:.875rem; opacity:.8; }
.picker-origin button:focus-visible,.picker-clear:focus-visible { outline:2px solid #72956a; outline-offset:2px; }
.picker-selected button { max-width:100%; overflow-wrap:anywhere; text-align:left; }
.picker-results article { padding:.85rem; }
.picker-results input { width:1.1rem; height:1.1rem; flex:0 0 auto; }
.picker-clear { justify-self:end; padding:.4rem .6rem; color:#54754a; text-decoration:underline; font-size:.9375rem; }
</style>
