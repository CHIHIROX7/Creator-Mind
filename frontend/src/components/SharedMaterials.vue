<script setup lang="ts">
import { computed, nextTick, onMounted, ref } from 'vue'
import { request, type Source } from '@/api/client'
interface Material { id: string; category: string; title: string; summary: string; content: string; source_url: string; license_url: string; resource_license: string; content_license: string; content_license_url: string; content_kind: string }
const emit = defineEmits<{ imported: [source: Source] }>()
const items = ref<Material[]>([])
const category = ref('全部')
const query = ref('')
const pending = ref('')
const error = ref('')
const loading = ref(true)
const selected = ref<Material>()
const dialog = ref<HTMLDialogElement>()
const categories = ['全部', '音乐', '美术', '人文历史', '科技']
const filtered = computed(() => items.value.filter(item => (category.value === '全部' || category.value === item.category) && (item.title + item.content + item.category).includes(query.value.trim())))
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
    <p class="shared-note">知识卡可预览、下载或加入个人素材库，用于创作、对话和图解。外部资源入口另附许可说明；加入时不会下载外部图片、录音或全文。</p>
    <div class="shared-filters"><div class="category-tabs" role="group" aria-label="素材分类"><button v-for="name in categories" :key="name" :aria-pressed="category === name" @click="category = name">{{ name }}</button></div><label>查找共享素材<input v-model="query" placeholder="搜索主题或关键词" /></label></div>
    <p v-if="loading" role="status">正在打开共享书架…</p>
    <div v-if="error" role="alert"><p>{{ error }}</p><button class="btn-secondary" @click="load">重新加载</button></div>
    <div v-if="!loading" class="shared-grid">
      <article v-for="item in filtered" :key="item.id" class="shared-card" :data-category="item.category">
        <button class="shared-cover" @click="preview(item)"><span>{{ item.category }} / 知识卡</span><h4>{{ item.title }}</h4><span>打开阅读 ↗</span></button>
        <div class="shared-card-body"><p>{{ item.summary }}</p><small>知识卡文字：CC0 · 外部资源许可另列</small><div class="shared-actions"><button class="btn-primary" :disabled="!!pending" @click="add(item)">{{ pending === item.id ? '加入中…' : '加入我的素材' }}</button><button class="btn-secondary" @click="preview(item)">预览</button></div><a :href="item.source_url" target="_blank" rel="noopener noreferrer">查看开放资源 ↗</a></div>
      </article>
      <p v-if="!filtered.length" class="shared-empty">暂无匹配素材，试试其他分类或关键词。</p>
    </div>
    <dialog v-if="selected" ref="dialog" class="shared-dialog" aria-label="共享素材预览" @cancel.prevent="close">
      <header><div><p>{{ selected.category }} · 本站知识卡</p><h3>{{ selected.title }}</h3></div><button class="btn-secondary" @click="close">关闭</button></header>
      <p class="shared-content">{{ selected.content }}</p>
      <section class="shared-license"><h4>来源与许可</h4><p>{{ selected.content_license }}</p><a :href="selected.content_license_url" target="_blank" rel="noopener noreferrer">查看知识卡许可 ↗</a><p class="mt-3">{{ selected.resource_license }}</p><a :href="selected.license_url" target="_blank" rel="noopener noreferrer">查看外部资源许可 ↗</a><p class="mt-3">知识卡为本站独立编写的文字说明，并非外部资源原件或翻译。</p></section>
      <p v-if="error" role="alert">{{ error }}</p><footer><button class="btn-primary" :disabled="!!pending" @click="add(selected)">加入我的素材并建立索引</button><button class="btn-secondary" @click="download(selected)">下载知识卡</button><a :href="selected.source_url" target="_blank" rel="noopener noreferrer" class="btn-secondary">访问开放资源 ↗</a></footer>
    </dialog>
  </section>
</template>

<style scoped>
.shared-intro { display:flex; justify-content:space-between; align-items:center; gap:1rem; border-bottom:1px solid #d6dfd2; padding:1.3rem 0; }.shared-intro h3 { font-family:SimSun,serif; font-size:1.8rem; color:#294f39; }.shared-intro p,.shared-intro > span { color:#6a8066; margin-top:0.5rem; font-size:1rem; }.shared-note { padding:1rem 0; color:#63775e; line-height:1.8; font-size:1.0625rem; }.shared-filters { display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:1rem; margin-bottom:1.5rem; }.category-tabs { display:flex; flex-wrap:wrap; gap:0.5rem; }.category-tabs button { padding:0.6rem 1rem; border:1px solid #cedbc6; border-radius:0.4rem; background:white; color:#516a47; }.category-tabs button[aria-pressed=true] { color:white; background:#254c3d; border-color:#254c3d; }.shared-filters label { display:grid; gap:0.4rem; color:#5c7157; }.shared-filters input { padding:0.6rem 0.8rem; border:1px solid #cbd8c3; border-radius:0.4rem; background:white; }.shared-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(min(100%,18rem),1fr)); gap:1.4rem; }.shared-card { border:1px solid #d3dfcd; border-radius:0.6rem; overflow:hidden; background:white; }.shared-cover { display:flex; flex-direction:column; justify-content:space-between; align-items:start; text-align:left; min-height:13rem; width:100%; padding:1.4rem; border-left:5px solid #77947b; background:linear-gradient(125deg,#edf2df,#e3eddf); transition:background 160ms ease; }.shared-cover:hover { background:#dce8d4; }.shared-cover span { color:#5c7756; font-size:1rem; }.shared-cover h4 { font-family:SimSun,serif; font-size:1.5rem; line-height:1.6; color:#2d4b35; margin:1rem 0; }.shared-card[data-category=音乐] .shared-cover { background:#eeeadf; border-color:#a58e65; }.shared-card[data-category=美术] .shared-cover { background:#e9e4df; border-color:#aa8974; }.shared-card[data-category=科技] .shared-cover { background:#e4edf0; border-color:#6e9099; }.shared-card-body { padding:1.2rem; display:grid; gap:0.9rem; }.shared-card-body p { font-size:1.0625rem; line-height:1.8; color:#52644e; }.shared-card-body small { font-size:0.95rem; color:#7a866f; }.shared-actions { display:flex; flex-wrap:wrap; gap:0.5rem; }.shared-card a,.shared-dialog a { color:#38644d; text-underline-offset:3px; }.shared-dialog { width:min(52rem,calc(100vw - 2rem)); max-height:85vh; padding:1.7rem; border:1px solid #becdb5; border-radius:0.7rem; color:#29442f; }.shared-dialog::backdrop { background:#18312680; }.shared-dialog header { display:flex; align-items:start; justify-content:space-between; gap:1rem; }.shared-dialog h3 { font-size:1.7rem; margin:0.5rem 0 1.3rem; }.shared-content { font-size:1.15rem; line-height:2; white-space:pre-wrap; }.shared-license { margin:1.5rem 0; padding:1rem; border-left:3px solid #a7bc95; background:#f2f5ec; line-height:1.8; }.shared-dialog footer { display:flex; flex-wrap:wrap; gap:0.7rem; }.shared-empty { padding:2rem; color:#698061; }@media(max-width:600px) { .shared-intro { align-items:start; flex-direction:column; } }
</style>
