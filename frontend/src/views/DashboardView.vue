<script setup lang="ts">
import { onMounted, ref } from 'vue'

import AppIcon from '@/components/AppIcon.vue'
import { api, type Source } from '@/api/client'
import { worksApi, type Work } from '@/api/works'

const sourceCount = ref<number | null>(null)
const sourceCountFailed = ref(false)
const recentSources = ref<Source[]>([])
const recentSourcesLoading = ref(true)
const recentSourcesFailed = ref(false)
const recentWorks = ref<Work[]>([])
const worksLoading = ref(true)
const worksFailed = ref(false)
async function loadWorks() {
  try { recentWorks.value = (await worksApi.list()).sort((a,b) => Date.parse(b.updated_at)-Date.parse(a.updated_at)).slice(0, 3) }
  catch { worksFailed.value = true }
  finally { worksLoading.value = false }
}

const shortcuts = [
  { number: '01', name: 'creation', title: '写一篇文章', description: '给出主题，选好资料，写出第一版。', action: '开始写作', icon: 'write' },
  { number: '02', name: 'works', title: '继续修改作品', description: '接着改已保存的稿子。', action: '打开作品', icon: 'works' },
  { number: '03', name: 'guide', title: '制作互动导读', description: '把文章拆成问题、解释和出处。', action: '整理一篇文章', icon: 'guide' },
  { number: '04', name: 'library', title: '整理参考素材', description: '导入、预览，留好来源。', action: '查看素材', icon: 'library' },
  { number: '05', name: 'conversations', title: '创作对话', description: '理清选题，查资料，再改草稿。', action: '开始对话', icon: 'chat' },
  { number: '06', name: 'diagrams', title: '制作知识图解', description: '把文章或素材整理成流程图和时间线。', action: '打开图解', icon: 'diagram' },
] as const

const sourceStatusLabels: Record<Source['status'], string> = {
  pending: '等待处理',
  processing: '处理中',
  ready: '可检索',
  failed: '处理失败',
  deleting: '删除中',
  deleted: '已删除',
}

const sourceKindLabels: Record<Source['kind'], string> = {
  fact: '参考资料',
  style: '风格样本',
}

async function loadDashboard() {
  const [countResult, sourcesResult] = await Promise.allSettled([
    api.countSources(),
    api.listSources(3, 0),
  ])

  if (countResult.status === 'fulfilled') sourceCount.value = countResult.value.total
  else sourceCountFailed.value = true

  if (sourcesResult.status === 'fulfilled') recentSources.value = sourcesResult.value
  else recentSourcesFailed.value = true
  recentSourcesLoading.value = false
}

onMounted(() => {
  void loadDashboard()
  void loadWorks()
})
</script>

<template>
  <div class="workbench">
    <section class="workbench-lead" aria-labelledby="workbench-heading">
      <div class="lead-copy">
        <p class="section-marker"><span>创作工作台</span><span aria-hidden="true">/</span><span>01</span></p>
        <h2 id="workbench-heading" class="editorial-title">今天，写一篇<br class="hidden sm:block" />站得住的文章</h2>
        <p class="lead-description">选好资料，写完草稿，再回头核对每个关键说法。</p>
        <div class="lead-actions">
          <RouterLink :to="{ name: 'creation' }" class="lead-primary">
            开始写作 <AppIcon name="arrow" class="h-5 w-5" />
          </RouterLink>
          <RouterLink :to="{ name: 'library' }" class="lead-secondary">
            添加素材 <AppIcon name="plus" class="h-5 w-5" />
          </RouterLink>
        </div>
      </div>

      <aside class="source-ledger" aria-labelledby="recent-sources-heading">
        <div class="ledger-heading">
          <div>
            <p class="ledger-kicker">资料架</p>
            <h3 id="recent-sources-heading">最近加入的资料</h3>
          </div>
          <RouterLink :to="{ name: 'library' }" class="ledger-all">
            全部 <AppIcon name="arrow" class="h-4 w-4" />
          </RouterLink>
        </div>

        <div class="source-total" aria-live="polite">
          <span v-if="sourceCount !== null">已有</span>
          <strong v-if="sourceCount !== null">{{ sourceCount }}</strong>
          <span v-else-if="sourceCountFailed">暂时无法读取</span>
          <span v-else>正在加载…</span>
          <span v-if="sourceCount !== null">份资料</span>
        </div>

        <div v-if="recentSourcesLoading" class="ledger-loading" role="status" aria-label="正在读取最近的资料">
          <span v-for="item in 3" :key="item" class="ledger-skeleton"></span>
        </div>
        <p v-else-if="recentSourcesFailed" class="ledger-empty" role="status">
          最近资料暂时读不到。<RouterLink :to="{ name: 'library' }">去素材库看看</RouterLink>
        </p>
        <p v-else-if="recentSources.length === 0" class="ledger-empty">
          这里还空着。<RouterLink :to="{ name: 'library' }">先添加一份资料</RouterLink>
        </p>
        <ul v-else class="source-list">
          <li v-for="(source, index) in recentSources" :key="source.id">
            <RouterLink :to="{ name: 'library' }" class="source-row" :aria-label="`在素材库查看 ${source.filename}`">
              <span class="source-number">{{ String(index + 1).padStart(2, '0') }}</span>
              <span class="source-main">
                <span class="source-name">{{ source.title || source.filename }}</span>
                <span class="source-meta">{{ sourceKindLabels[source.kind] }} · {{ sourceStatusLabels[source.status] }}</span>
              </span>
              <AppIcon name="arrow" class="source-arrow h-4 w-4" />
            </RouterLink>
          </li>
        </ul>
      </aside>
    </section>

    <section class="work-index" aria-labelledby="work-index-heading">
      <div class="index-heading">
        <div>
          <p class="section-marker"><span>常用入口</span><span aria-hidden="true">/</span><span>02</span></p>
          <h2 id="work-index-heading">从这里继续</h2>
        </div>
        <p>选一个动作，接着往下做。</p>
      </div>

      <nav class="index-list" aria-label="常用操作">
        <RouterLink v-for="item in shortcuts" :key="item.name" :to="{ name: item.name }" class="index-item">
          <span class="index-top"><span class="index-number">{{ item.number }}<span aria-hidden="true"> /</span></span><AppIcon :name="item.icon" class="index-icon" /></span>
          <span class="index-title">{{ item.title }}</span>
          <span class="index-description">{{ item.description }}</span>
          <span class="index-action">{{ item.action }} <AppIcon name="arrow" class="h-4 w-4" /></span>
        </RouterLink>
      </nav>
    </section>

    <section class="recent-manuscripts" aria-labelledby="recent-work-heading">
      <div class="recent-work-head"><div><p class="section-marker">稿件架 / 03</p><h2 id="recent-work-heading">接着上次写</h2></div><RouterLink :to="{ name: 'works' }" class="ledger-all">全部作品 <AppIcon name="arrow" class="h-4 w-4" /></RouterLink></div>
      <p v-if="worksLoading" role="status" class="recent-work-empty">正在读取最近稿件…</p>
      <p v-else-if="worksFailed" role="status" class="recent-work-empty">最近稿件暂时无法读取，<RouterLink :to="{ name: 'works' }">去作品页重新查看</RouterLink>。</p>
      <div v-else-if="!recentWorks.length" class="recent-work-empty"><AppIcon name="works" class="h-6 w-6" /><p>还没有保存的稿件。写完第一篇后，在编辑器中点击“保存到作品”。</p><RouterLink :to="{ name: 'creation' }">去写第一篇</RouterLink></div>
      <div v-else class="recent-work-list"><RouterLink v-for="work in recentWorks" :key="work.id" :to="{ name: 'creation', query: { workId: work.id } }" class="recent-work-row"><AppIcon name="works" class="h-6 w-6" /><span class="min-w-0 flex-1"><strong>{{ work.title }}</strong><span>更新于 {{ new Date(work.updated_at).toLocaleDateString('zh-CN') }}</span></span><span class="recent-work-action">继续编辑<AppIcon name="arrow" class="h-4 w-4" /></span></RouterLink></div>
    </section>
    <section class="first-note" aria-label="使用提示">
      <span class="first-note-mark" aria-hidden="true">A</span>
      <div>
        <h2>先把资料放进来</h2>
        <p>导入你要参考的文章或文档。写作时可以按主题查找，生成后再逐条检查正文依据。</p>
      </div>
      <RouterLink :to="{ name: 'library' }" class="first-note-link">去素材库 <AppIcon name="arrow" class="h-4 w-4" /></RouterLink>
    </section>
  </div>
</template>

<style scoped>
.workbench {
  --workbench-ink: #183f38;
  --workbench-line: #d9e2de;
  display: grid;
  gap: clamp(1.5rem, 3vw, 2.5rem);
  color: #22262e;
}

.workbench-lead {
  display: grid;
  grid-template-columns: minmax(0, 1.25fr) minmax(18rem, 0.75fr);
  gap: clamp(2rem, 6vw, 6rem);
  align-items: stretch;
  padding: clamp(1.25rem, 3vw, 2rem) clamp(1rem, 2vw, 2rem);
  border-bottom: 1px solid var(--workbench-line);
}

.section-marker,
.ledger-kicker {
  display: flex;
  align-items: center;
  gap: 0.65rem;
  margin: 0;
  color: #477568;
  font-size: 1rem;
  font-weight: 650;
  letter-spacing: 0.11em;
  text-transform: uppercase;
}

.section-marker span[aria-hidden="true"] {
  color: #a8b8b2;
  font-weight: 400;
}

.editorial-title {
  max-width: 12ch;
  margin: 1.6rem 0 0;
  color: #202822;
  font-family: 'Noto Serif SC', 'Songti SC', STSong, SimSun, serif;
  font-size: clamp(2.65rem, 4.5vw, 4rem);
  font-weight: 650;
  letter-spacing: -0.075em;
  line-height: 1.18;
}

.lead-description {
  max-width: 34rem;
  margin: 1.4rem 0 0;
  padding-left: 1rem;
  border-left: 2px solid #8cc9b7;
  color: #59645f;
  font-size: clamp(1.125rem, 1.4vw, 1.25rem);
  line-height: 1.8;
}

.lead-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.8rem;
  margin-top: 2rem;
}

.lead-primary,
.lead-secondary {
  display: inline-flex;
  min-height: 3.6rem;
  align-items: center;
  justify-content: center;
  gap: 1.15rem;
  padding: 0.75rem 1.15rem;
  border: 1px solid var(--workbench-ink);
  font-size: 1.125rem;
  font-weight: 650;
  transition: color 180ms ease, background-color 180ms ease, border-color 180ms ease, transform 180ms ease;
}

.lead-primary {
  background: var(--workbench-ink);
  color: white;
}

.lead-secondary {
  background: transparent;
  color: var(--workbench-ink);
}

.lead-primary:hover,
.lead-secondary:hover {
  transform: translateY(-2px);
}

.lead-primary:hover {
  border-color: #245a4f;
  background: #245a4f;
}

.lead-secondary:hover {
  background: #e9f4f0;
}

.lead-primary :deep(svg),
.lead-secondary :deep(svg),
.ledger-all :deep(svg),
.first-note-link :deep(svg) {
  transition: transform 180ms ease;
}

.lead-primary:hover :deep(svg),
.lead-secondary:hover :deep(svg),
.ledger-all:hover :deep(svg),
.first-note-link:hover :deep(svg) {
  transform: translateX(3px);
}

.source-ledger {
  align-self: center;
  padding-left: clamp(1.25rem, 3vw, 2.5rem);
  border-left: 1px solid var(--workbench-line);
}

.ledger-heading {
  display: flex;
  align-items: end;
  justify-content: space-between;
  gap: 1rem;
}

.ledger-kicker {
  margin-bottom: 0.45rem;
  color: #83928b;
  font-size: 1rem;
  letter-spacing: 0.14em;
}

.ledger-heading h3,
.index-heading h2,
.first-note h2 {
  margin: 0;
  color: #26332d;
  font-size: 1.375rem;
  font-weight: 650;
  letter-spacing: -0.04em;
}

.ledger-all,
.first-note-link {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  color: var(--workbench-ink);
  font-size: 1.125rem;
  font-weight: 600;
  white-space: nowrap;
}

.source-total {
  display: flex;
  align-items: baseline;
  gap: 0.4rem;
  margin-top: 1.25rem;
  color: #68746e;
  font-size: 1.125rem;
}

.source-total strong {
  color: var(--workbench-ink);
  font-size: 2rem;
  font-weight: 600;
  letter-spacing: -0.06em;
  line-height: 1;
}

.source-total .source-total-muted {
  color: #95a19b;
}

.source-count-skeleton {
  display: inline-block;
  width: 2.1rem;
  height: 1.45rem;
  border-radius: 0.2rem;
  background: #e6ece9;
  animation: count-pulse 1.2s ease-in-out infinite alternate;
}

.source-list {
  margin: 1rem 0 0;
  padding: 0;
  border-top: 1px solid var(--workbench-line);
  list-style: none;
}

.source-list li {
  border-bottom: 1px solid var(--workbench-line);
}

.source-row {
  display: grid;
  grid-template-columns: 2rem minmax(0, 1fr) 1.25rem;
  align-items: center;
  gap: 0.75rem;
  min-height: 4.25rem;
  padding: 0.55rem 0.35rem;
  transition: background-color 160ms ease, padding 160ms ease;
}

.source-row:hover {
  padding-right: 0.65rem;
  padding-left: 0.65rem;
  background: #f0f7f4;
}

.source-number {
  color: #719283;
  font-family: Georgia, serif;
  font-size: 1.125rem;
  font-style: italic;
}

.source-main {
  display: grid;
  min-width: 0;
  gap: 0.2rem;
}

.source-name {
  overflow: hidden;
  color: #2c3832;
  font-size: 1.1875rem;
  font-weight: 600;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.source-meta {
  color: #7b8881;
  font-size: 1.125rem;
}

.source-arrow {
  color: #7b968a;
  opacity: 0;
  transform: translateX(-4px);
  transition: opacity 160ms ease, transform 160ms ease;
}

.source-row:hover .source-arrow,
.source-row:focus-visible .source-arrow {
  opacity: 1;
  transform: translateX(0);
}

.ledger-empty {
  margin: 1rem 0 0;
  padding: 1rem 0;
  border-top: 1px solid var(--workbench-line);
  color: #78847e;
  font-size: 1.0625rem;
  line-height: 1.7;
}

.ledger-empty a {
  color: var(--workbench-ink);
  font-weight: 600;
  text-decoration: underline;
  text-decoration-color: #9dc9bb;
  text-underline-offset: 3px;
}

.ledger-loading {
  display: grid;
  gap: 0.8rem;
  margin-top: 1rem;
}

.ledger-skeleton {
  height: 3.2rem;
  border-top: 1px solid var(--workbench-line);
  background: linear-gradient(90deg, transparent, rgba(214, 239, 232, 0.45), transparent);
  background-size: 200% 100%;
  animation: ledger-shimmer 1.3s linear infinite;
}

.work-index {
  padding: 0 clamp(1rem, 2vw, 2rem);
}

.index-heading {
  display: flex;
  align-items: end;
  justify-content: space-between;
  gap: 1.5rem;
  margin-bottom: 1.4rem;
}

.index-heading h2 {
  margin-top: 0.4rem;
  font-size: 1.75rem;
}

.index-heading > p {
  margin: 0 0 0.15rem;
  color: #7a857f;
  font-size: 1.125rem;
}

.index-list {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  border-top: 1px solid var(--workbench-line);
  border-bottom: 1px solid var(--workbench-line);
}

.index-item {
  display: flex;
  min-height: 15.5rem;
  flex-direction: column;
  padding: 1.25rem 1rem 1.1rem;
  border-right: 1px solid var(--workbench-line);
  transition: background-color 180ms ease, padding-top 180ms ease;
}

.index-item:first-child {
  padding-left: 0.25rem;
}

.index-item:last-child {
  border-right: 0;
  padding-right: 0.25rem;
}

.index-item:hover {
  padding-top: 1rem;
  background: #f4f8f6;
}

.index-number {
  color: #5e927e;
  font-family: Georgia, 'Times New Roman', serif;
  font-size: 2.35rem;
  font-style: italic;
  letter-spacing: -0.07em;
  line-height: 1;
}

.index-number span {
  color: #abc7bb;
  font-size: 1.5rem;
}

.index-title {
  position: relative;
  width: fit-content;
  margin-top: 1.25rem;
  color: #24322c;
  font-size: 1.4375rem;
  font-weight: 650;
  letter-spacing: -0.035em;
}

.index-title::after {
  position: absolute;
  right: 0;
  bottom: -0.25rem;
  left: 0;
  height: 2px;
  background: #73af98;
  content: '';
  transform: scaleX(0);
  transform-origin: left;
  transition: transform 180ms ease;
}

.index-item:hover .index-title::after,
.index-item:focus-visible .index-title::after {
  transform: scaleX(1);
}

.index-description {
  margin-top: 1rem;
  color: #707a74;
  font-size: 1.1875rem;
  line-height: 1.7;
}

.index-action {
  display: inline-flex;
  align-items: center;
  gap: 0.45rem;
  width: fit-content;
  margin-top: auto;
  padding-top: 1.1rem;
  color: var(--workbench-ink);
  font-size: 1.125rem;
  font-weight: 600;
}

.index-action :deep(svg) {
  transition: transform 180ms ease;
}

.index-item:hover .index-action :deep(svg) {
  transform: translateX(4px);
}

.first-note {
  display: flex;
  align-items: center;
  gap: 1rem;
  margin: 0 clamp(1rem, 2vw, 2rem);
  padding: 1.15rem 1.3rem;
  border-left: 3px solid #82b9a5;
  background: #eef6f2;
}

.first-note-mark {
  display: grid;
  width: 2.4rem;
  height: 2.4rem;
  flex: 0 0 auto;
  place-items: center;
  border: 1px solid #a7cdbd;
  border-radius: 50%;
  color: #477568;
  font-family: Georgia, serif;
  font-size: 1.125rem;
  font-style: italic;
}

.first-note h2 {
  font-size: 1.25rem;
}

.first-note p {
  margin: 0.25rem 0 0;
  color: #68756e;
  font-size: 1.0625rem;
  line-height: 1.6;
}

.first-note-link {
  margin-left: auto;
}

@keyframes count-pulse {
  from { opacity: 0.55; }
  to { opacity: 1; }
}

@keyframes ledger-shimmer {
  to { background-position: -200% 0; }
}

@media (max-width: 1100px) {
  .workbench-lead {
    grid-template-columns: minmax(0, 1fr) minmax(16rem, 0.8fr);
    gap: 2.25rem;
  }

  .index-list {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }

  .index-item:nth-child(3) {
    border-right: 0;
  }

  .index-item:nth-child(n + 4) {
    border-top: 1px solid var(--workbench-line);
  }
}

@media (max-width: 760px) {
  .workbench-lead {
    grid-template-columns: 1fr;
    gap: 2rem;
    padding-top: 1rem;
  }

  .source-ledger {
    padding: 1.25rem 0 0;
    border-top: 1px solid var(--workbench-line);
    border-left: 0;
  }

  .index-list {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .index-item:nth-child(3) {
    border-right: 1px solid var(--workbench-line);
  }

  .index-item:nth-child(2n) {
    border-right: 0;
  }

  .index-item:nth-child(n + 3) {
    border-top: 1px solid var(--workbench-line);
  }

  .index-item {
    min-height: 14rem;
    padding-right: 0.8rem;
    padding-left: 0.8rem;
  }

  .index-item:first-child,
  .index-item:last-child {
    padding-right: 0.8rem;
    padding-left: 0.8rem;
  }
}

@media (max-width: 520px) {
  .editorial-title {
    font-size: clamp(2.35rem, 12vw, 3.5rem);
  }

  .index-heading {
    align-items: start;
    flex-direction: column;
    gap: 0.4rem;
  }

  .index-list {
    grid-template-columns: 1fr;
  }

  .index-item,
  .index-item:first-child,
  .index-item:last-child {
    min-height: 0;
    padding: 1rem 0.25rem;
    border-right: 0;
  }

  .index-item + .index-item {
    border-top: 1px solid var(--workbench-line);
  }

  .index-number {
    font-size: 1.8rem;
  }

  .index-title {
    margin-top: 0.8rem;
  }

  .index-action {
    margin-top: 0.5rem;
    padding-top: 0.35rem;
  }

  .first-note {
    display: grid;
    grid-template-columns: auto minmax(0, 1fr);
    align-items: start;
    column-gap: 0.75rem;
    padding: 1rem;
  }

  .first-note > div {
    grid-column: 2;
    min-width: 0;
  }

  .first-note-link {
    grid-column: 2;
    width: fit-content;
    margin: 0.5rem 0 0;
  }
}

@media (prefers-reduced-motion: reduce) {
  .workbench *,
  .workbench *::before,
  .workbench *::after {
    animation-duration: 0.01ms !important;
    transition-duration: 0.01ms !important;
  }
}

.lead-primary,.lead-secondary { border-radius:0.5rem; }
.source-ledger { background:#f0f5ed; border:1px solid #d5e1cf; border-radius:0.8rem; padding:1.5rem; }
.index-top { display:flex; align-items:center; justify-content:space-between; gap:0.75rem; }
.index-icon { width:1.6rem; height:1.6rem; color:#73956e; }
.index-list { gap:0.75rem; border:0; }
.index-item,.index-item:first-child,.index-item:last-child { padding:1.2rem; border:1px solid #d3dfcd; border-top:3px solid #a2bc92; border-radius:0.35rem 0.35rem 0.7rem 0.7rem; background:#fff; }
.index-item:hover { padding-top:1.2rem; background:#f0f6ed; }
.index-title { font-size:1.375rem; }
.index-number { font-size:1.9rem; }
.index-description { font-size:1.125rem; line-height:1.8; }
.recent-manuscripts { margin:0 clamp(1rem,2vw,2rem); }
.recent-work-head { display:flex; flex-wrap:wrap; align-items:end; justify-content:space-between; gap:1rem; margin-bottom:1rem; }
.recent-work-head h2 { margin-top:0.4rem; font-size:1.6rem; font-weight:600; color:#2d452c; }
.recent-work-list { border:1px solid #d4dfce; border-radius:0.75rem; background:white; overflow:hidden; }
.recent-work-row { display:flex; align-items:center; gap:1rem; padding:1rem 1.25rem; color:#55764c; transition:background-color 160ms ease; }
.recent-work-row + .recent-work-row { border-top:1px solid #e1e8dc; }
.recent-work-row:hover { background:#f0f6ec; }
.recent-work-row > svg { flex-shrink:0; }
.recent-work-row strong { display:block; overflow-wrap:anywhere; color:#354b2f; font-size:1.1875rem; font-weight:600; }
.recent-work-row span > span { display:block; margin-top:0.3rem; color:#7a8c70; font-size:1rem; }
.recent-work-action { display:flex; align-items:center; gap:0.5rem; font-size:1.0625rem; }
.recent-work-empty { display:flex; flex-wrap:wrap; align-items:center; gap:0.75rem; border:1px dashed #c8d8bf; border-radius:0.6rem; padding:1.3rem; color:#73846b; font-size:1.0625rem; line-height:1.7; }
.recent-work-empty p { flex:1; min-width:12rem; margin:0; }
.recent-work-empty a { color:#326647; text-decoration:underline; text-underline-offset:4px; }
@media(max-width:760px) { .source-ledger { padding:1.2rem; } .index-item:nth-child(3),.index-item:nth-child(2n) { border:1px solid #d3dfcd; border-top:3px solid #a2bc92; } }
@media(max-width:520px) { .recent-work-row { flex-wrap:wrap; } .recent-work-action { margin-left:2.5rem; } .index-item + .index-item { border-top:3px solid #a2bc92; } }
</style>
