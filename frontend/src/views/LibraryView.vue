<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'

import { api, type Source } from '../api/client'
import SharedMaterials from '../components/SharedMaterials.vue'
import ResearchPanel from '../components/ResearchPanel.vue'
import SourcePreview from '../components/SourcePreview.vue'

const libraryTab = ref<'all' | 'shared' | 'personal'>('all')
function imported(source: Source) { libraryTab.value = 'personal'; uploadMessage.value = `已加入「${source.title}」，正在建立索引`; void loadSources(0) }
const filter = ref('')
const visibleSources = computed(() => sources.value.filter(source => `${source.title} ${source.filename}`.toLocaleLowerCase().includes(filter.value.trim().toLocaleLowerCase())))
function fileType(source: Source) { return source.content_type.startsWith('image/') ? '图片' : source.content_type === 'application/pdf' ? 'PDF' : /\.md|\.markdown/i.test(source.filename) ? 'MD' : 'TXT' }
const pageSize = 20
const maxFileSize = 20 * 1024 * 1024
const sources = ref<Source[]>([])
const selectedFile = ref<File | null>(null)
const fileInput = ref<HTMLInputElement | null>(null)
const sourceUrl = ref('')
const page = ref(0)
const hasNextPage = ref(false)
const loading = ref(false)
const uploading = ref(false)
const dragging = ref(false)
const listError = ref('')
const uploadError = ref('')
const uploadMessage = ref('')
const previewSource = ref<Source>()
const deletingId = ref('')
const dateFormat = new Intl.DateTimeFormat('zh-CN', { dateStyle: 'short', timeStyle: 'short' })
const sizeFormat = new Intl.NumberFormat('zh-CN', { maximumFractionDigits: 1 })

const sourceStatusLabels: Record<string, string> = {
  pending: '等待索引',
  processing: '索引中',
  ready: '可检索',
  failed: '索引失败',
  deleting: '删除中',
  deleted: '已删除',
}
function formatStatus(status: string) {
  return sourceStatusLabels[status] ?? status
}

async function loadSources(nextPage = page.value) {
  loading.value = true
  listError.value = ''
  try {
    const rows = await api.listSources(pageSize + 1, nextPage * pageSize)
    sources.value = rows.slice(0, pageSize)
    page.value = nextPage
    hasNextPage.value = rows.length > pageSize
  } catch (error) {
    listError.value = error instanceof Error ? error.message : '无法加载素材'
  } finally {
    loading.value = false
  }
}

function selectFile(event: Event) {
  const input = event.target as HTMLInputElement
  selectedFile.value = input.files?.[0] ?? null
  uploadError.value = ''
  uploadMessage.value = ''
}

function dropFile(event: DragEvent) {
  dragging.value = false
  if (uploading.value) return
  const file = event.dataTransfer?.files[0]
  if (!file) return
  if (!/\.(pdf|md|markdown|txt|png|jpe?g|webp)$/i.test(file.name)) {
    uploadError.value = '请选择 PDF、Markdown、TXT 或支持的图片文件。'
    return
  }
  selectedFile.value = file
  uploadError.value = ''
  uploadMessage.value = ''
}

async function upload() {
  const file = selectedFile.value
  if (!file || uploading.value || loading.value) return

  uploadError.value = ''
  uploadMessage.value = ''
  if (file.size > maxFileSize) {
    uploadError.value = '文件大小不能超过 20 MiB'
    return
  }

  uploading.value = true
  try {
    const source = await api.uploadSource(file, sourceUrl.value.trim())
    uploadMessage.value = `已导入「${source.filename}」，正在建立索引`
    selectedFile.value = null
    sourceUrl.value = ''
    if (fileInput.value) fileInput.value.value = ''
    await loadSources(0)
  } catch (error) {
    uploadError.value = error instanceof Error ? error.message : '素材上传失败'
  } finally {
    uploading.value = false
  }
}

async function removeSource(source: Source) {
  if (deletingId.value || !window.confirm(`确定删除素材“${source.filename}”及其索引吗？`)) return
  deletingId.value = source.id
  listError.value = ''
  try {
    await api.deleteSource(source.id)
    await loadSources(page.value)
  } catch (error) {
    listError.value = error instanceof Error ? error.message : '素材删除失败，请重试。'
  } finally {
    deletingId.value = ''
  }
}

async function reprocess(source: Source) {
  if (deletingId.value) return
  deletingId.value = source.id
  listError.value = ''
  try {
    if (source.status === 'failed') await api.retrySource(source.id)
    else await api.reindexSource(source.id)
    await loadSources(page.value)
  } catch (error) {
    listError.value = error instanceof Error ? error.message : '素材处理无法启动，请重试。'
  } finally { deletingId.value = '' }
}

function formatSize(bytes: number) {
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${sizeFormat.format(bytes / 1024)} KiB`
  return `${sizeFormat.format(bytes / (1024 * 1024))} MiB`
}

onMounted(() => loadSources())
</script>

<template>
  <div class="space-y-6">
    <div class="page-heading">
      <h2 class="page-main-title">作品与素材库</h2>
      <p class="mt-2 text-sm text-ink-500">上传你有权使用的文章和参考资料，并保留来源。</p>
    </div>

    <nav class="flex flex-wrap gap-3" aria-label="素材来源"><button class="btn-secondary" :aria-pressed="libraryTab === 'all'" @click="libraryTab = 'all'">全部素材</button><button class="btn-secondary" :aria-pressed="libraryTab === 'shared'" @click="libraryTab = 'shared'">共享素材</button><button class="btn-secondary" :aria-pressed="libraryTab === 'personal'" @click="libraryTab = 'personal'">我的素材</button></nav>
    <SharedMaterials v-if="libraryTab !== 'personal'" @imported="imported" />
    <div v-show="libraryTab !== 'shared'" class="space-y-6">
    <p class="text-ink-500">你上传或加入的资料保存在当前账号中，不会自动发布到共享书架。</p>
    <ResearchPanel :materials="sources" />
    <section class="library-workspace grid items-start gap-6 xl:grid-cols-[minmax(0,1fr)_340px]">
      <article class="panel min-w-0 overflow-hidden">
        <div class="flex items-center justify-between gap-3 border-b border-ink-100 p-5">
          <div><h3 class="panel-heading">资料书架</h3><p class="mt-1 text-xs text-ink-500">第 {{ page + 1 }} 页 · {{ sources.length }} 份资料</p></div>
          <button type="button" class="btn-secondary px-3 py-2 text-xs" :disabled="loading || uploading" @click="loadSources()">
            刷新
          </button>
        </div>
        <p v-if="listError" role="alert" class="px-5 py-3 text-sm text-rose-700">{{ listError }}</p>
        <div class="shelf-filter"><label for="shelf-filter">查找本页资料</label><input id="shelf-filter" v-model="filter" type="search" placeholder="输入文件名或标题" /></div>
        <div class="material-shelf" :aria-busy="loading">
          <article v-for="source in visibleSources" :key="source.id" class="material-card">
            <button type="button" class="material-cover" :data-kind="fileType(source)" :aria-label="'查看 ' + source.filename" @click="previewSource = source">
              <span class="cover-type">{{ fileType(source) }}</span>
              <span class="cover-title">{{ source.title || source.filename }}</span>
              <span class="cover-bottom"><span>打开阅读</span><svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><path d="M4 12h15m-6-6 6 6-6 6" /></svg></span>
            </button>
            <div class="material-info">
              <h4>{{ source.filename }}</h4>
              <span class="source-status" :data-status="source.status" :title="source.error ?? undefined">{{ formatStatus(source.status) }}</span>
              <p>{{ formatSize(source.size_bytes) }} · {{ dateFormat.format(new Date(source.created_at)) }}</p>
              <a v-if="source.source_url" :href="source.source_url" target="_blank" rel="noopener noreferrer" class="material-origin">查看原始来源</a>
              <div class="material-actions">
                <button type="button" class="btn-primary" @click="previewSource = source">阅读 / 下载</button>
                <RouterLink v-if="source.status === 'ready' && source.kind === 'fact'" :to="{ name: 'conversations', query: { source: source.id } }" class="btn-secondary">围绕资料对话</RouterLink>
                <RouterLink v-if="source.status === 'ready' && source.kind === 'fact'" :to="{ name: 'diagrams', query: { sourceId: source.id } }" class="btn-secondary">生成图解</RouterLink><details class="material-more"><summary>更多操作</summary><div>
                  <button v-if="source.status === 'failed' || source.status === 'ready'" type="button" :disabled="!!deletingId || uploading" @click="reprocess(source)">{{ deletingId === source.id ? '正在提交…' : source.status === 'failed' ? '重试处理' : '重新建立索引' }}</button>
                  <button type="button" class="text-rose-700" :disabled="!!deletingId || uploading" @click="removeSource(source)">{{ deletingId === source.id ? '处理中…' : '删除素材' }}</button>
                </div></details>
              </div>
            </div>
          </article>
          <p v-if="!visibleSources.length && !listError" class="shelf-empty" role="status">{{ loading ? '正在整理资料架…' : sources.length ? '本页没有匹配的资料，试试其他关键词。' : '资料架还空着。从右侧添加第一份参考资料。' }}</p>
        </div>
        <div v-if="page > 0 || hasNextPage" class="flex justify-end gap-2 border-t border-ink-100 p-4">
          <button type="button" class="btn-secondary px-3 py-2 text-xs" :disabled="page === 0 || loading || uploading"
            @click="loadSources(page - 1)">上一页</button>
          <button type="button" class="btn-secondary px-3 py-2 text-xs" :disabled="!hasNextPage || loading || uploading"
            @click="loadSources(page + 1)">下一页</button>
        </div>
      </article>

      <form class="import-panel panel space-y-4 p-5" @submit.prevent="upload">
        <div class="file-drop" :class="{ 'is-dragging': dragging }" @dragover.prevent="dragging = !uploading" @dragleave.self="dragging = false" @drop.prevent="dropFile">
          <p>{{ dragging ? '松开即可选择文件' : '把资料拖到这里' }}</p>
          <span>或使用下方文件选择器；选择后点击上传</span>
          <p v-if="selectedFile" role="status" class="file-selection">已选：{{ selectedFile.name }}</p>
        </div>
        <h3 class="panel-heading">导入素材</h3>
        <div class="space-y-2">
          <label for="source-file" class="block text-sm font-medium text-ink-800">选择文件</label>
          <input id="source-file" ref="fileInput" type="file" accept=".pdf,.md,.markdown,.txt,.png,.jpg,.jpeg,.webp" :required="!selectedFile"
            :disabled="uploading" aria-describedby="source-file-help" class="source-file-input block w-full text-sm text-ink-700" @change="selectFile" />
          <p id="source-file-help" class="text-xs text-ink-500">支持 PDF、Markdown、TXT、PNG、JPEG 和 WebP，单文件上限 20 MiB。图片索引需要配置视觉模型。</p>
        </div>
        <div class="space-y-2">
          <label for="source-url" class="block text-sm font-medium text-ink-800">来源链接（选填）</label>
          <input id="source-url" v-model="sourceUrl" type="url" placeholder="https://"
            maxlength="2083" :disabled="uploading"
            class="w-full rounded-xl border border-ink-200 px-3 py-2 text-sm text-ink-800" />
        </div>
        <button type="submit" class="btn-primary" :disabled="!selectedFile || uploading || loading">
          {{ uploading ? '正在上传…' : '上传素材' }}
        </button>
        <p v-if="uploadError" role="alert" class="text-sm text-rose-700">{{ uploadError }}</p>
        <p v-if="uploadMessage" role="status" class="break-all text-sm text-brand-700">{{ uploadMessage }}</p>
      </form>
    </section>
    </div>
    <SourcePreview v-if="previewSource" :key="previewSource.id" :source="previewSource" @close="previewSource = undefined" />
  </div>
</template>

<style scoped>
.shelf-filter { display:grid; gap:0.4rem; padding:1rem 1.25rem; border-bottom:1px solid #e0e7de; color:#57715e; font-size:1.0625rem; background:#fbfdfb; }
.shelf-filter input { min-width:0; width:100%; padding:0.65rem 0.8rem; border:1px solid #cbd9cb; border-radius:0.5rem; background:white; }
.material-shelf { display:grid; grid-template-columns:repeat(auto-fit,minmax(min(100%,18rem),1fr)); align-items:start; gap:1.4rem; padding:1.3rem; background:#fbfcf9; }
.material-card { min-width:0; padding-bottom:1rem; border-bottom:1px solid #d8e2d5; }
.material-cover { position:relative; display:flex; flex-direction:column; width:100%; min-height:14rem; padding:1.4rem 1.3rem 1.1rem 1.7rem; border:1px solid #bcd0bd; border-left:7px solid #6b9175; border-radius:0.25rem 0.7rem 0.7rem 0.25rem; background:#eaf2e8; text-align:left; color:#284a32; box-shadow:3px 4px 0 #dbe5d7; transition:transform 180ms ease,box-shadow 180ms ease; }
.material-cover[data-kind=PDF] { background:#eef0e7; border-left-color:#8a9163; }
.material-cover[data-kind=图片] { background:#e9eff3; border-left-color:#67899a; color:#345568; }
.material-cover:hover { transform:translateY(-4px) rotate(-0.5deg); box-shadow:4px 8px 0 #dbe5d7; }
.cover-type { width:fit-content; padding:0.2rem 0.5rem; border:1px solid currentColor; font-size:1rem; letter-spacing:0.06em; }
.cover-title { display:-webkit-box; -webkit-line-clamp:3; -webkit-box-orient:vertical; overflow:hidden; overflow-wrap:anywhere; margin:1rem 0; font-family:'Songti SC',SimSun,serif; font-size:1.5rem; font-weight:600; line-height:1.5; }
.cover-bottom { display:flex; justify-content:space-between; align-items:center; width:100%; margin-top:auto; padding-top:0.8rem; border-top:1px solid #bdcdb9; font-size:1rem; }
.cover-bottom svg { width:1.3rem; height:1.3rem; }
.material-info { padding:1.2rem 0.2rem 0; }
.material-info h4 { margin:0 0 0.7rem; font-size:1.125rem; font-weight:600; overflow-wrap:anywhere; }
.material-info > p { margin:0.65rem 0; font-size:1rem; color:#6f7f6a; }
.material-origin { display:block; margin-bottom:0.75rem; color:#326647; font-size:1rem; text-decoration:underline; }
.material-actions { display:flex; flex-wrap:wrap; align-items:center; gap:0.6rem; }
.material-actions > button,.material-actions > a { font-size:1.0625rem; padding:0.55rem 0.7rem; }
.material-more { width:100%; margin-top:0.25rem; font-size:1rem; color:#62785f; }
.material-more summary { cursor:pointer; width:fit-content; padding:0.3rem 0; }
.material-more > div { display:flex; flex-wrap:wrap; gap:0.75rem; padding-top:0.6rem; }
.material-more button { padding:0.4rem 0.65rem; border:1px solid #d0dccb; border-radius:0.4rem; background:white; }
.shelf-empty { grid-column:1/-1; padding:2.5rem 0.5rem; text-align:center; color:#6a7e65; }
.source-file-input::file-selector-button { padding:0.6rem 0.8rem; margin:0 0.6rem 0.5rem 0; border:1px solid #bacfb9; border-radius:0.5rem; background:#eff5ec; color:#315c39; cursor:pointer; font:inherit; }
@media(min-width:1280px) { .import-panel { position:sticky; top:6rem; } }
</style>
