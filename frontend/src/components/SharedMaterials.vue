<script setup lang="ts">
import { computed, nextTick, onMounted, ref, watch } from 'vue'
import { request, type Source } from '@/api/client'
interface Material { id: string; category: string; title: string; summary: string; content: string; source_url: string; source_title?: string; source_verified: boolean; license_url: string; resource_license: string; content_license: string; content_license_url: string; content_kind: string }
const emit = defineEmits<{ imported: [source: Source] }>()
const items = ref<Material[]>([])
const category = ref('全部')
const query = ref('')
const pending = ref('')
const error = ref('')
const loading = ref(true)
const selected = ref<Material>()
const dialog = ref<HTMLDialogElement>()
const page = ref(1)
const pageSize = 24
const categories = computed(() => ['全部', ...new Set(items.value.map(item => item.category))])
const filtered = computed(() => items.value.filter(item => (category.value === '全部' || category.value === item.category) && (item.title + item.content + item.category).includes(query.value.trim())))
const pageCount = computed(() => Math.max(1, Math.ceil(filtered.value.length / pageSize)))
const visible = computed(() => filtered.value.slice((page.value - 1) * pageSize, page.value * pageSize))
watch([category, query], () => { page.value = 1 })
async function load() {
  loading.value = true; error.value = ''
  try { items.value = await request<Material[]>('/shared-materials', {}, { private: true }) }
  catch (err) { error.value = err instanceof Error ? err.message : '共享素材暂时无法读取' }
  finally { loading.value = false }
}
async function preview(item: Material) { selected.value = item; await nextTick(); dialog.value?.showModal() }
function close() { dialog.value?.close(); selected.value = undefined }
async function add(item: Material) {
  if (pending.value) return
  pending.value = item.id; error.value = ''
  try { const source = await request<Source>(`/shared-materials/${item.id}/import`, { method: 'POST' }, { private: true }); close(); emit('imported', source) }
  catch (err) { error.value = err instanceof Error ? err.message : '加入素材库失败，请重试' }
  finally { pending.value = '' }
}
function download(item: Material) {
  const text = `${item.title}\n分类：${item.category}\n\n${item.content}\n\n知识卡许可：${item.content_license}\n${item.content_license_url}\n参考资源：${item.source_url}\n外部资源许可：${item.resource_license}\n${item.license_url}\n说明：此文件为本站知识卡，不包含外部资源原件。`
  const url = URL.createObjectURL(new Blob([text], { type: 'text/plain;charset=utf-8' }))
  const link = document.createElement('a'); link.href = url; link.download = item.id + '.txt'; link.click(); setTimeout(() => URL.revokeObjectURL(url), 30000)
}
onMounted(load)
</script>

<template>
  <section class="shared-library">
    <header class="shared-intro"><div><h3>共享知识书架</h3><p>从一个概念开始，找到下一篇文章的线索。</p></div><span>{{ items.length }} 张知识卡 · 所有账号可用</span></header>
    <p class="shared-note">共享知识卡对所有账号开放，可按分类查找，并用于创作、对话、导读与图解。每张卡展示完整介绍和可追溯的专题来源；生成内容时，模型会按问题检索相应来源页面。</p>
    <div class="shared-filters"><div class="category-tabs" role="group" aria-label="素材分类"><button v-for="name in categories" :key="name" :aria-pressed="category === name" @click="category = name">{{ name }}</button></div><label>查找共享素材<input v-model="query" placeholder="搜索主题或关键词" /></label></div>
    <p v-if="loading" role="status">正在打开共享书架…</p>
    <div v-if="error" role="alert"><p>{{ error }}</p><button class="btn-secondary" @click="load">重新加载</button></div>
    <div v-if="!loading" class="shared-grid">
      <article v-for="item in visible" :key="item.id" class="shared-card" :data-category="item.category">
        <button class="shared-cover" @click="preview(item)"><span>{{ item.category }} / 知识卡</span><h4>{{ item.title }}</h4><span>打开阅读 ↗</span></button>
        <div class="shared-card-body"><div class="shared-source"><span>资料来源</span><a :href="item.source_url" target="_blank" rel="noopener noreferrer">{{ item.source_title || item.title }} ↗</a></div><p class="shared-card-content">{{ item.content }}</p><small>{{ item.category }} · {{ item.content.length }} 字 · 来源页面供用户和模型溯源</small><div class="shared-actions"><button class="btn-primary" :disabled="!!pending" @click="add(item)">{{ pending === item.id ? '加入中…' : '保存知识卡副本' }}</button><button class="btn-secondary" @click="preview(item)">来源与许可</button></div></div>
      </article>
      <p v-if="!filtered.length" class="shared-empty">暂无匹配素材，试试其他分类或关键词。</p>
    </div>
    <nav v-if="pageCount > 1" class="shared-pagination" aria-label="共享素材分页">
      <button class="btn-secondary" :disabled="page === 1" @click="page--">上一页</button>
      <span>第 {{ page }} / {{ pageCount }} 页 · {{ filtered.length }} 张</span>
      <button class="btn-secondary" :disabled="page === pageCount" @click="page++">下一页</button>
    </nav>
    <dialog v-if="selected" ref="dialog" class="shared-dialog" aria-label="共享素材预览" @cancel.prevent="close">
      <header><div><p>{{ selected.category }} · 本站知识卡</p><h3>{{ selected.title }}</h3></div><button class="btn-secondary" @click="close">关闭</button></header>
      <p class="shared-content">{{ selected.content }}</p>
      <section class="shared-source shared-preview-source"><span>资料来源 · 用户可打开，模型按需检索</span><a :href="selected.source_url" target="_blank" rel="noopener noreferrer">{{ selected.source_title || selected.title }} ↗</a><small>{{ selected.source_url }}</small></section>
      <section class="shared-license"><h4>来源与许可</h4><p>{{ selected.content_license }}</p><a :href="selected.content_license_url" target="_blank" rel="noopener noreferrer">查看知识卡许可 ↗</a><p class="mt-3">{{ selected.resource_license }}</p><a :href="selected.license_url" target="_blank" rel="noopener noreferrer">查看外部资源许可 ↗</a><p class="mt-3">知识卡为本站独立编写的文字说明，并非外部资源原件或翻译。</p></section>
      <p v-if="error" role="alert">{{ error }}</p><footer><button class="btn-primary" :disabled="!!pending" @click="add(selected)">保存知识卡副本</button><button class="btn-secondary" @click="download(selected)">下载知识卡</button><a :href="selected.source_url" target="_blank" rel="noopener noreferrer" class="btn-secondary">访问参考资源 ↗</a></footer>
    </dialog>
  </section>
</template>

<style scoped>
.shared-intro { display:flex; justify-content:space-between; align-items:center; gap:1rem; border-bottom:1px solid #d6dfd2; padding:1.3rem 0; }.shared-intro h3 { font-family:SimSun,serif; font-size:1.8rem; color:#294f39; }.shared-intro p,.shared-intro > span { color:#6a8066; margin-top:0.5rem; font-size:1rem; }.shared-note { padding:1rem 0; color:#63775e; line-height:1.8; font-size:1.0625rem; }.shared-filters { display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:1rem; margin-bottom:1.5rem; }.category-tabs { display:flex; flex-wrap:wrap; gap:0.5rem; }.category-tabs button { padding:0.6rem 1rem; border:1px solid #cedbc6; border-radius:0.4rem; background:white; color:#516a47; }.category-tabs button[aria-pressed=true] { color:white; background:#254c3d; border-color:#254c3d; }.shared-filters label { display:grid; gap:0.4rem; color:#5c7157; }.shared-filters input { padding:0.6rem 0.8rem; border:1px solid #cbd8c3; border-radius:0.4rem; background:white; }.shared-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(min(100%,18rem),1fr)); gap:1.4rem; }.shared-card { border:1px solid #d3dfcd; border-radius:0.6rem; overflow:hidden; background:white; }.shared-cover { display:flex; flex-direction:column; justify-content:space-between; align-items:start; text-align:left; min-height:13rem; width:100%; padding:1.4rem; border-left:5px solid #77947b; background:linear-gradient(125deg,#edf2df,#e3eddf); transition:background 160ms ease; }.shared-cover:hover { background:#dce8d4; }.shared-cover span { color:#5c7756; font-size:1rem; }.shared-cover h4 { font-family:SimSun,serif; font-size:1.5rem; line-height:1.6; color:#2d4b35; margin:1rem 0; }.shared-card[data-category=音乐] .shared-cover { background:#eeeadf; border-color:#a58e65; }.shared-card[data-category=美术] .shared-cover { background:#e9e4df; border-color:#aa8974; }.shared-card[data-category=科技] .shared-cover { background:#e4edf0; border-color:#6e9099; }.shared-card-body { padding:1.2rem; display:grid; gap:0.9rem; }.shared-card-body p { font-size:1.0625rem; line-height:1.8; color:#52644e; }.shared-card-content { white-space:pre-line; }.shared-source { display:grid; gap:0.3rem; padding:0.8rem; border-left:3px solid #91aa7e; background:#f3f6ee; font-size:0.94rem; }.shared-source span,.shared-source small { color:#6e8065; overflow-wrap:anywhere; }.shared-source a { font-weight:600; }.shared-preview-source { margin:1rem 0; }.shared-card-body small { font-size:0.95rem; color:#7a866f; }.shared-actions { display:flex; flex-wrap:wrap; gap:0.5rem; }.shared-card a,.shared-dialog a { color:#38644d; text-underline-offset:3px; }.shared-dialog { width:min(52rem,calc(100vw - 2rem)); max-height:85vh; padding:1.7rem; border:1px solid #becdb5; border-radius:0.7rem; color:#29442f; }.shared-dialog::backdrop { background:#18312680; }.shared-dialog header { display:flex; align-items:start; justify-content:space-between; gap:1rem; }.shared-dialog h3 { font-size:1.7rem; margin:0.5rem 0 1.3rem; }.shared-content { font-size:1.15rem; line-height:2; white-space:pre-wrap; }.shared-fetch-note { padding:0.8rem 1rem; border-left:3px solid #a7bc95; background:#f2f5ec; color:#60765a; line-height:1.7; }.shared-license { margin:1.5rem 0; padding:1rem; border-left:3px solid #a7bc95; background:#f2f5ec; line-height:1.8; }.shared-dialog footer { display:flex; flex-wrap:wrap; gap:0.7rem; }.shared-empty { padding:2rem; color:#698061; }.shared-pagination { display:flex; justify-content:center; align-items:center; gap:1rem; margin-top:1.5rem; color:#63775e; }@media(max-width:600px) { .shared-intro { align-items:start; flex-direction:column; }.shared-pagination { flex-wrap:wrap; } }
</style>
