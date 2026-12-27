<script setup lang="ts">
import { onMounted, ref } from 'vue'

import { api } from '../api/client'

const sourceCount = ref<number | null>(null)
const sourceCountFailed = ref(false)

onMounted(async () => {
  try {
    const { total } = await api.countSources()
    sourceCount.value = total
  } catch {
    sourceCountFailed.value = true
  }
})

const shortcuts = [
  { name: 'creation', title: '写一篇文章', description: '从主题出发，生成草稿并核对引用。', action: '开始写作' },
  { name: 'works', title: '继续修改作品', description: '打开已保存的文章，继续编辑和完善。', action: '查看作品' },
  { name: 'library', title: '整理参考素材', description: '导入文章、文档或图片，为写作积累依据。', action: '查看素材库' },
  { name: 'conversations', title: '和助手聊想法', description: '聊选题、查资料、写文章，再带到编辑器继续打磨。', action: '开始对话' },
]
</script>

<template>
  <div class="space-y-6">
    <section class="studio-hero grid gap-8 rounded-3xl border border-brand-200/70 bg-brand-50 p-6 sm:p-9 lg:grid-cols-[minmax(0,1fr)_220px] lg:items-center">
      <div>
        <h2 class="text-2xl font-semibold leading-snug tracking-tight text-ink-950 sm:text-3xl">把想法写成有依据的文章</h2>
        <p class="mt-4 max-w-xl text-sm leading-7 text-ink-600">选择参考素材，完成草稿，再逐条查看重要表述的依据。最终的修改与发布由你决定。</p>
        <div class="mt-6 flex flex-wrap gap-3">
          <RouterLink :to="{ name: 'creation' }" class="btn-primary">开始创作 <span aria-hidden="true">→</span></RouterLink>
          <RouterLink :to="{ name: 'library' }" class="btn-secondary">导入素材</RouterLink>
        </div>
      </div>
      <div class="studio-stat rounded-2xl border border-white/90 bg-white/90 p-6 shadow-[0_16px_40px_-30px_rgba(24,63,56,0.45)]">
        <p class="text-sm text-ink-500">已导入素材</p>
        <p class="mt-3 text-ink-950" aria-live="polite">
          <template v-if="sourceCount !== null"><span class="text-4xl font-semibold tracking-tight">{{ sourceCount }}</span><span class="ml-2 text-sm text-ink-400">份</span></template>
          <span v-else class="text-sm">{{ sourceCountFailed ? '暂时无法读取' : '正在加载…' }}</span>
        </p>
        <RouterLink :to="{ name: 'library' }" class="mt-4 inline-block text-xs font-medium text-brand-700">管理我的素材 →</RouterLink>
      </div>
    </section>

    <section class="grid gap-4 md:grid-cols-3" aria-label="常用操作">
      <RouterLink v-for="item in shortcuts" :key="item.name" :to="{ name: item.name }"
                  class="panel flex flex-col p-6 transition hover:border-brand-300 hover:shadow-float">
        <h3 class="text-base font-semibold text-ink-950">{{ item.title }}</h3>
        <p class="mt-3 flex-1 text-sm leading-6 text-ink-500">{{ item.description }}</p>
        <span class="mt-6 text-sm font-medium text-brand-700">{{ item.action }} <span aria-hidden="true">→</span></span>
      </RouterLink>
    </section>
    <section class="rounded-2xl border border-ink-200 bg-white p-6">
      <h3 class="text-sm font-semibold text-ink-900">第一次使用？从一份参考资料开始</h3>
      <p class="mt-2 text-sm leading-7 text-ink-500">先在素材库导入你有权使用的资料，等待处理完成。写作时选择与主题相关的素材，即可在草稿旁查看引用和核查结果。</p>
    </section>
  </div>
</template>
