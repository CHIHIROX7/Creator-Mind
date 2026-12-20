<script setup lang="ts">
import { computed, onMounted, ref, watchEffect } from 'vue'

import { api, type Source, type SourceEvidence } from '../api/client'

const pageSize = 20
const indexRefreshMs = 5000
const maxFileSize = 20 * 1024 * 1024
const sources = ref<Source[]>([])
const selectedFile = ref<File | null>(null)
const fileInput = ref<HTMLInputElement | null>(null)
const sourceUrl = ref('')
const page = ref(0)
const hasNextPage = ref(false)
const loading = ref(false)
const uploading = ref(false)
const retryingSourceId = ref<string | null>(null)
const listError = ref('')
const refreshFailed = ref(false)
const indexRetryError = ref('')
const uploadError = ref('')
const uploadMessage = ref('')
const searchQuery = ref('')
const searchResults = ref<SourceEvidence[] | null>(null)
const searchError = ref('')
const searching = ref(false)
const downloadingSourceId = ref<string | null>(null)
const downloadError = ref('')
const operationInProgress = computed(() => loading.value || uploading.value || retryingSourceId.value !== null)
const pendingIndexes = computed(() => sources.value.some((source) => source.index_status === 'pending'))
const indexStatuses = {
  pending: { label: '等待索引', style: 'bg-amber-50 text-amber-700' },
  ready: { label: '可检索', style: 'bg-brand-50 text-brand-700' },
  failed: { label: '索引失败', style: 'bg-rose-50 text-rose-700' },
}
const dateFormat = new Intl.DateTimeFormat('zh-CN', { dateStyle: 'short', timeStyle: 'short' })
const sizeFormat = new Intl.NumberFormat('zh-CN', { maximumFractionDigits: 1 })

function showSources(rows: Source[]) {
  sources.value = rows.slice(0, pageSize)
  hasNextPage.value = rows.length > pageSize
  listError.value = ''
  refreshFailed.value = false
}

async function loadSources(nextPage = page.value) {
  if (loading.value || retryingSourceId.value !== null) return
  loading.value = true
  refreshFailed.value = false
  listError.value = ''
  indexRetryError.value = ''
  try {
    const rows = await api.listSources(pageSize + 1, nextPage * pageSize)
    showSources(rows)
    page.value = nextPage
  } catch (error) {
    listError.value = error instanceof Error ? error.message : '无法加载素材'
  } finally {
    loading.value = false
  }
}

watchEffect((onCleanup) => {
  if (!pendingIndexes.value || operationInProgress.value) return

  const offset = page.value * pageSize
  let cancelled = false
  let refreshing = false
  const timer = window.setInterval(async () => {
    if (document.hidden || refreshing) return
    refreshing = true
    try {
      const rows = await api.listSources(pageSize + 1, offset)
      if (cancelled) return
      showSources(rows)
    } catch {
      if (!cancelled) refreshFailed.value = true
    } finally {
      refreshing = false
    }
  }, indexRefreshMs)

  // A manual action or page change takes precedence over an older background response.
  onCleanup(() => {
    cancelled = true
    window.clearInterval(timer)
  })
})

async function retryIndex(source: Source) {
  if (operationInProgress.value || source.index_status !== 'failed') return
  retryingSourceId.value = source.id
  indexRetryError.value = ''
  try {
    const updatedSource = await api.retrySourceIndex(source.id)
    sources.value = sources.value.map((item) => item.id === source.id ? updatedSource : item)
  } catch (error) {
    indexRetryError.value = error instanceof Error ? error.message : '无法重试索引'
  } finally {
    retryingSourceId.value = null
  }
}

async function searchMaterials() {
  const query = searchQuery.value.trim()
  if (!query || searching.value) return

  searching.value = true
  searchError.value = ''
  searchResults.value = null
  try {
    const { evidence } = await api.searchSources(query)
    searchResults.value = evidence
  } catch (error) {
    searchError.value = error instanceof Error ? error.message : '无法检索素材'
  } finally {
    searching.value = false
  }
}

async function downloadSource(id: string, filename: string) {
  if (downloadingSourceId.value !== null) return
  downloadingSourceId.value = id
  downloadError.value = ''
  try {
    const blob = await api.downloadSource(id)
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = filename
    document.body.append(link)
    try {
      link.click()
    } finally {
      link.remove()
      window.setTimeout(() => URL.revokeObjectURL(url), 1000)
    }
  } catch (error) {
    downloadError.value = `「${filename}」下载失败：${error instanceof Error ? error.message : '请重试'}`
  } finally {
    downloadingSourceId.value = null
  }
}

function selectFile(event: Event) {
  const input = event.target as HTMLInputElement
  selectedFile.value = input.files?.[0] ?? null
  uploadError.value = ''
  uploadMessage.value = ''
}

async function upload() {
  const file = selectedFile.value
  if (!file || operationInProgress.value) return

  uploadError.value = ''
  uploadMessage.value = ''
  if (file.size > maxFileSize) {
    uploadError.value = '文件大小不能超过 20 MiB'
    return
  }

  uploading.value = true
  try {
    const source = await api.uploadSource(file, sourceUrl.value.trim())
    uploadMessage.value = `已导入「${source.filename}」`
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

function formatSize(bytes: number) {
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${sizeFormat.format(bytes / 1024)} KiB`
  return `${sizeFormat.format(bytes / (1024 * 1024))} MiB`
}

onMounted(() => loadSources())
</script>

<template>
  <div class="space-y-6">
    <div>
      <h2 class="text-2xl font-semibold text-ink-950">作品与素材库</h2>
      <p class="mt-2 text-sm text-ink-500">上传你有权使用的文章和参考资料，并保留来源。</p>
      <p v-if="downloadError" role="alert" class="mt-2 text-sm text-rose-700">{{ downloadError }}</p>
    </div>

    <section class="panel space-y-4 p-5" aria-labelledby="material-search-heading">
      <h3 id="material-search-heading" class="panel-heading">检索素材</h3>
      <form role="search" class="flex flex-col gap-2 sm:flex-row" @submit.prevent="searchMaterials">
        <label for="material-search" class="sr-only">检索内容</label>
        <input
          id="material-search"
          v-model="searchQuery"
          type="search"
          maxlength="400"
          placeholder="输入问题或要找的内容"
          class="min-w-0 flex-1 rounded-xl border border-ink-200 px-3 py-2 text-sm text-ink-800"
        />
        <button type="submit" class="btn-primary" :disabled="!searchQuery.trim() || searching">
          检索
        </button>
      </form>
      <p v-if="searching" role="status" class="text-sm text-ink-500">正在检索素材…</p>
      <p v-else-if="searchError" role="alert" class="text-sm text-rose-700">{{ searchError }}</p>
      <template v-else-if="searchResults">
        <p role="status" class="text-sm text-ink-500">
          {{ searchResults.length ? `找到 ${searchResults.length} 条相关片段` : '没有找到相关素材。' }}
        </p>
        <ul v-if="searchResults.length" class="divide-y divide-ink-100 rounded-xl border border-ink-100">
          <li v-for="item in searchResults" :key="item.chunk_id" class="space-y-2 p-4 text-sm">
            <div class="flex flex-wrap items-baseline gap-x-3 gap-y-1">
              <p class="min-w-0 break-all font-medium text-ink-900">{{ item.filename }}</p>
              <span v-if="item.page_number !== null" class="text-xs text-ink-500">第 {{ item.page_number }} 页</span>
              <span v-if="item.section" class="break-all text-xs text-ink-500">{{ item.section }}</span>
              <a v-if="item.source_url" :href="item.source_url" target="_blank" rel="noopener noreferrer"
                class="text-xs text-brand-700 underline underline-offset-2">原始来源</a>
              <button type="button" class="text-xs text-brand-700 underline underline-offset-2 disabled:opacity-60"
                :disabled="downloadingSourceId !== null" @click="downloadSource(item.source_id, item.filename)">
                {{ downloadingSourceId === item.source_id ? '正在下载…' : '下载原文件' }}
              </button>
            </div>
            <blockquote class="whitespace-pre-wrap break-words text-ink-700">{{ item.excerpt }}</blockquote>
          </li>
        </ul>
      </template>
    </section>

    <section class="grid items-start gap-6 xl:grid-cols-[minmax(0,1.6fr)_360px]">
      <article class="panel min-w-0 overflow-hidden">
        <div class="flex items-center justify-between gap-3 border-b border-ink-100 p-5">
          <div>
            <h3 class="panel-heading">全部素材</h3>
            <p v-if="pendingIndexes" role="status" class="mt-1 text-xs text-ink-500">
              {{ refreshFailed ? '索引状态更新失败，稍后自动重试。' : '有素材正在等待索引，状态会自动更新。' }}
            </p>
          </div>
          <button type="button" class="btn-secondary px-3 py-2 text-xs" :disabled="operationInProgress" @click="loadSources()">
            刷新
          </button>
        </div>
        <p v-if="listError" role="alert" class="px-5 py-3 text-sm text-rose-700">{{ listError }}</p>
        <p v-if="indexRetryError" role="alert" class="px-5 py-3 text-sm text-rose-700">{{ indexRetryError }}</p>
        <div class="overflow-x-auto" :aria-busy="loading">
          <table class="w-full min-w-[740px] text-left">
            <thead class="bg-ink-50 text-[11px] font-medium text-ink-500">
              <tr>
                <th scope="col" class="px-5 py-3">文件名</th>
                <th scope="col" class="px-5 py-3">大小</th>
                <th scope="col" class="px-5 py-3">来源</th>
                <th scope="col" class="px-5 py-3">索引状态</th>
                <th scope="col" class="px-5 py-3">导入时间</th>
                <th scope="col" class="px-5 py-3">操作</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-ink-100 text-sm text-ink-700">
              <tr v-for="source in sources" :key="source.id">
                <td class="max-w-64 break-all px-5 py-3 font-medium">{{ source.filename }}</td>
                <td class="whitespace-nowrap px-5 py-3">{{ formatSize(source.size_bytes) }}</td>
                <td class="px-5 py-3">
                  <a v-if="source.source_url" :href="source.source_url" target="_blank" rel="noopener noreferrer"
                    class="text-brand-700 underline underline-offset-2">原始来源</a>
                  <span v-else>本地文件</span>
                </td>
                <td class="px-5 py-3">
                  <span
                    class="inline-flex whitespace-nowrap rounded-full px-2 py-1 text-xs font-medium"
                    :class="indexStatuses[source.index_status].style"
                  >{{ indexStatuses[source.index_status].label }}</span>
                  <p v-if="source.index_error" class="mt-1 break-words text-xs text-rose-700">{{ source.index_error }}</p>
                  <button
                    v-if="source.index_status === 'failed'"
                    type="button"
                    class="btn-secondary mt-2 whitespace-nowrap px-3 py-1.5 text-xs"
                    :disabled="operationInProgress"
                    @click="retryIndex(source)"
                  >
                    {{ retryingSourceId === source.id ? '正在提交…' : '重试索引' }}
                  </button>
                </td>
                <td class="whitespace-nowrap px-5 py-3">{{ dateFormat.format(new Date(source.created_at)) }}</td>
                <td class="whitespace-nowrap px-5 py-3">
                  <button type="button" class="btn-secondary px-3 py-1.5 text-xs"
                    :disabled="downloadingSourceId !== null" @click="downloadSource(source.id, source.filename)">
                    {{ downloadingSourceId === source.id ? '正在下载…' : '下载原文件' }}
                  </button>
                </td>
              </tr>
              <tr v-if="!sources.length && !listError">
                <td colspan="6" class="px-5 py-14 text-center text-ink-500">
                  {{ loading ? '正在加载素材…' : '还没有素材' }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        <div v-if="page > 0 || hasNextPage" class="flex justify-end gap-2 border-t border-ink-100 p-4">
          <button type="button" class="btn-secondary px-3 py-2 text-xs" :disabled="page === 0 || operationInProgress"
            @click="loadSources(page - 1)">上一页</button>
          <button type="button" class="btn-secondary px-3 py-2 text-xs" :disabled="!hasNextPage || operationInProgress"
            @click="loadSources(page + 1)">下一页</button>
        </div>
      </article>

      <form class="panel space-y-4 p-5" @submit.prevent="upload">
        <h3 class="panel-heading">导入素材</h3>
        <div class="space-y-2">
          <label for="source-file" class="block text-sm font-medium text-ink-800">选择文件</label>
          <input id="source-file" ref="fileInput" type="file" accept=".pdf,.md,.txt" required
            :disabled="uploading" aria-describedby="source-file-help" class="block w-full text-sm text-ink-700" @change="selectFile" />
          <p id="source-file-help" class="text-xs text-ink-500">支持 PDF、Markdown 和 TXT，单文件上限 20 MiB。</p>
        </div>
        <div class="space-y-2">
          <label for="source-url" class="block text-sm font-medium text-ink-800">来源链接（选填）</label>
          <input id="source-url" v-model="sourceUrl" type="url" placeholder="https://"
            maxlength="2083" :disabled="uploading"
            class="w-full rounded-xl border border-ink-200 px-3 py-2 text-sm text-ink-800" />
        </div>
        <button type="submit" class="btn-primary" :disabled="!selectedFile || operationInProgress">
          {{ uploading ? '正在上传…' : '上传素材' }}
        </button>
        <p v-if="uploadError" role="alert" class="text-sm text-rose-700">{{ uploadError }}</p>
        <p v-if="uploadMessage" role="status" class="break-all text-sm text-brand-700">{{ uploadMessage }}</p>
      </form>
    </section>
  </div>
</template>
