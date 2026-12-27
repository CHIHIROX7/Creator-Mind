<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { worksApi, type Work } from '@/api/works'
import { useAuthStore } from '@/stores/auth'
import { useDraftsStore } from '@/stores/drafts'

const router = useRouter()
const auth = useAuthStore()
const drafts = useDraftsStore()
const works = ref<Work[]>([])
const loading = ref(true)
const error = ref('')
const removing = ref('')

async function load() {
  loading.value = true
  error.value = ''
  try { works.value = await worksApi.list() }
  catch (err) { error.value = err instanceof Error ? err.message : '作品暂时无法读取。' }
  finally { loading.value = false }
}

function edit(work: Work) {
  drafts.saveCreation(auth.user!.id, work.title, {
    type: 'doc', content: work.content.split(/\r?\n/).map((line) => ({
      type: 'paragraph', content: line ? [{ type: 'text', text: line }] : [],
    })),
  }, work.id)
  void router.push({ name: 'creation' })
}

async function remove(work: Work) {
  if (removing.value || !window.confirm(`确定删除作品“${work.title}”吗？`)) return
  removing.value = work.id
  try { await worksApi.remove(work.id); works.value = works.value.filter((item) => item.id !== work.id) }
  catch (err) { error.value = err instanceof Error ? err.message : '作品删除失败。' }
  finally { removing.value = '' }
}

onMounted(load)
</script>

<template>
  <div class="mx-auto max-w-5xl space-y-6">
    <header>
      <h2 class="text-2xl font-semibold tracking-tight text-ink-950">我的作品</h2>
      <p class="mt-2 text-sm text-ink-500">保存的文章会保留在账号中，可以随时继续编辑。</p>
    </header>
    <p v-if="error" role="alert" class="rounded-xl bg-rose-50 p-4 text-sm text-rose-700">{{ error }}</p>
    <div v-if="loading" class="panel p-8 text-center text-ink-500">正在读取作品…</div>
    <div v-else-if="!works.length" class="panel px-6 py-14 text-center">
      <p class="text-lg font-medium text-ink-800">还没有保存的文章</p>
      <p class="mt-2 text-sm text-ink-500">写完第一篇文章后，点击“保存到作品”。</p>
      <RouterLink :to="{ name: 'creation' }" class="btn-primary mt-5">开始创作</RouterLink>
    </div>
    <ul v-else class="divide-y divide-ink-100 overflow-hidden rounded-2xl border border-ink-200 bg-white">
      <li v-for="work in works" :key="work.id" class="flex flex-col gap-4 p-5 sm:flex-row sm:items-center sm:justify-between sm:px-6">
        <div class="min-w-0">
          <h3 class="truncate text-base font-semibold text-ink-950">{{ work.title }}</h3>
          <p class="mt-1 line-clamp-2 whitespace-pre-wrap text-sm leading-6 text-ink-500">{{ work.content }}</p>
          <time class="mt-2 block text-xs text-ink-400">更新于 {{ new Date(work.updated_at).toLocaleString('zh-CN') }}</time>
        </div>
        <div class="flex shrink-0 gap-2">
          <button type="button" class="btn-secondary" @click="edit(work)">继续编辑</button>
          <button type="button" class="rounded-xl border border-rose-200 px-4 py-2 text-sm text-rose-700 hover:bg-rose-50" :disabled="removing === work.id" @click="remove(work)">{{ removing === work.id ? '删除中…' : '删除' }}</button>
        </div>
      </li>
    </ul>
  </div>
</template>
