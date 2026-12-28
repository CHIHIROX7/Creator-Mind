<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import AppIcon from '@/components/AppIcon.vue'
import { useRoute, useRouter } from 'vue-router'
import { worksApi, type Work, type Project } from '@/api/works'
import { useAuthStore } from '@/stores/auth'
import SaveWorkDialog from '@/components/SaveWorkDialog.vue'
import WorkThumbnail from '@/components/WorkThumbnail.vue'
import { editingLocation, type EditingLocation } from '@/utils/editingHistory'

const router = useRouter()
const route = useRoute()
const projectPage = computed(() => typeof route.params.projectId === 'string')
const auth = useAuthStore()
const works = ref<Work[]>([])
const loading = ref(true)
const error = ref('')
const removing = ref('')
const query = ref('')
const sort = ref('recent')
const projects = ref<Project[]>([])
const selectedProject = ref(typeof route.params.projectId === 'string' ? route.params.projectId : 'all')
watch(() => route.params.projectId, id => { selectedProject.value = typeof id === 'string' ? id : 'all' })
const locations = ref<Record<string, EditingLocation>>({})
const newProject = ref('')
const projectBusy = ref(false)
const moving = ref<Work>()
const typeNames = { article: '文章', diagram: '知识图解', guide: '互动导读' }
const projectWorks = computed(() => works.value.filter(work => work.project_id === selectedProject.value))
const recentWork = computed(() => [...projectWorks.value].sort((a, b) => Date.parse(locations.value[b.id]?.at || b.updated_at) - Date.parse(locations.value[a.id]?.at || a.updated_at))[0])
function coverNumber(id: string) { return Array.from(id).reduce((n, c) => n + c.charCodeAt(0), 0) % 3 }
const currentProject = computed(() => projects.value.find(project => project.id === selectedProject.value))
async function createProject() {
  if (projectBusy.value || !newProject.value.trim()) return
  projectBusy.value = true
  error.value = ''
  try { const project = await worksApi.createProject(newProject.value.trim()); projects.value.unshift(project); selectedProject.value = project.id; newProject.value = ''; void router.push({ name: 'project-detail', params: { projectId: project.id } }) }
  catch (err) { error.value = err instanceof Error ? err.message : '项目创建失败' }
  finally { projectBusy.value = false }
}
async function renameProject() {
  if (!currentProject.value || projectBusy.value) return
  const title = window.prompt('修改项目名称', currentProject.value.title)
  if (!title?.trim()) return
  projectBusy.value = true
  try { Object.assign(currentProject.value, await worksApi.renameProject(currentProject.value.id, title.trim())) }
  catch (err) { error.value = err instanceof Error ? err.message : '项目改名失败' }
  finally { projectBusy.value = false }
}
function moved(work: Work) {
  works.value = works.value.map(item => item.id === work.id ? work : item)
  moving.value = undefined
}

function wordCount(content: string) { return Array.from(content.replace(/\s/g, '')).length.toLocaleString('zh-CN') }
const filteredWorks = computed(() => {
  const keyword = query.value.trim().toLocaleLowerCase()
  return works.value.filter(work => (selectedProject.value === 'all' || (selectedProject.value === 'unfiled' ? !work.project_id : work.project_id === selectedProject.value))).filter(work => `${work.title} ${work.content}`.toLocaleLowerCase().includes(keyword))
    .sort((a, b) => sort.value === 'title' ? a.title.localeCompare(b.title, 'zh-CN') : Date.parse(sort.value === 'editing' ? locations.value[b.id]?.at || b.updated_at : b.updated_at) - Date.parse(sort.value === 'editing' ? locations.value[a.id]?.at || a.updated_at : a.updated_at))
})

async function load() {
  loading.value = true
  error.value = ''
  try {
    const [first, folders] = await Promise.all([worksApi.list(), worksApi.projects()])
    const rows = [...first]
    let page = first
    while (page.length === 200) { page = await worksApi.list(rows.length); rows.push(...page) }
    works.value = rows
    projects.value = folders
    locations.value = Object.fromEntries(rows.flatMap(work => { const location = editingLocation(auth.user!.id, work.id); return location ? [[work.id, location]] : [] }))
  }
  catch (err) { error.value = err instanceof Error ? err.message : '作品暂时无法读取。' }
  finally { loading.value = false }
}

function edit(work: Work) {
  if (work.kind === 'diagram' || work.kind === 'guide') {
    void router.push({ name: work.kind === 'diagram' ? 'diagrams' : 'guide', query: { savedWorkId: work.id, ...(locations.value[work.id] ? { [work.kind === 'diagram' ? 'nodeIndex' : 'cardIndex']: String(locations.value[work.id].position) } : {}) } })
    return
  }
  void router.push({ name: 'creation', query: { workId: work.id, ...(locations.value[work.id] ? { cursor: String(locations.value[work.id].position) } : {}) } })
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
  <div class="works-room">
    <section v-if="projectPage && currentProject" class="project-detail-hero" :class="'cover-' + coverNumber(currentProject.id)">
      <RouterLink :to="{ name: 'works' }" class="project-back">← 全部创作项目</RouterLink>
      <div class="project-hero-grid"><div class="project-cover" aria-hidden="true"><span>CREATORMIND / COLLECTION</span><b>{{ currentProject.title.slice(0, 1) }}</b><i>文章 · 图解 · 导读</i></div><div class="project-summary"><p class="works-caption">创作项目 / {{ projectWorks.length }} 份作品</p><h2>{{ currentProject.title }}</h2><button type="button" class="text-brand-700 underline" :disabled="projectBusy" @click="renameProject">修改项目名称</button><p>把同一主题的文字、图解与问题，整理在一处。</p><div class="project-stats"><span v-for="(label, kind) in typeNames" :key="kind"><strong>{{ projectWorks.filter(work => (work.kind || 'article') === kind).length }}</strong>{{ label }}</span></div><div class="flex flex-wrap gap-3"><RouterLink :to="{ name: 'creation', query: { projectId: currentProject.id } }" class="btn-primary">在此项目写文章 →</RouterLink><button v-if="recentWork" type="button" class="btn-secondary" @click="edit(recentWork)">继续最近的编辑</button></div><p v-if="recentWork" class="recent-project-work">最近：{{ recentWork.title }} · {{ locations[recentWork.id]?.label || '已保存作品' }}</p></div></div>
    </section>
    <div v-else-if="projectPage && !loading && !currentProject" class="panel p-6" role="alert">项目不存在或当前账号无权访问。<RouterLink :to="{ name: 'works' }" class="ml-3 underline">返回作品库</RouterLink></div>
    <header v-if="!projectPage" class="works-heading">
      <div><p class="works-caption">稿件归档 / {{ loading ? '正在读取' : works.length + ' 份已保存' }}</p><h2>我的作品</h2><p class="works-intro">一个创作项目，收好文章、图解与导读。</p></div>
      <RouterLink :to="{ name: 'creation' }" class="btn-primary"><AppIcon name="write" class="h-5 w-5" />写一篇新文章</RouterLink>
    </header>
    <section v-if="!projectPage" class="project-shelf panel p-5" aria-label="创作项目">
      <div class="flex flex-wrap items-end justify-between gap-4"><div><p class="works-caption">PROJECTS / 创作项目</p><h3 class="mt-2 text-xl font-semibold">按主题收好每一份创作</h3></div><form class="flex flex-wrap gap-2" @submit.prevent="createProject"><input v-model="newProject" aria-label="新项目名称" class="rounded-lg border p-2" maxlength="100" required placeholder="新项目名称" /><button class="btn-primary" :disabled="projectBusy">新建项目</button></form></div>
      <div class="mt-5 flex flex-wrap gap-3"><button type="button" class="project-folder" :aria-pressed="selectedProject === 'all'" @click="selectedProject = 'all'">全部作品 <span>{{ works.length }}</span></button><button type="button" class="project-folder" :aria-pressed="selectedProject === 'unfiled'" @click="selectedProject = 'unfiled'">未归入项目</button><RouterLink v-for="project in projects" :key="project.id" class="project-folder" :class="'cover-' + coverNumber(project.id)" :to="{ name: 'project-detail', params: { projectId: project.id } }"><span class="folder-cover-letter" aria-hidden="true">{{ project.title.slice(0, 1) }}</span><svg aria-hidden="true" viewBox="0 0 24 24" class="h-6 w-6" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M3 7V5h7l2 2h9v13H3Z" /></svg>{{ project.title }}<span>{{ works.filter(work => work.project_id === project.id).length }}</span></RouterLink></div>
      <div v-if="currentProject" class="mt-4 flex items-center gap-3"><span>{{ currentProject.title }}</span><button type="button" class="text-brand-700 underline" :disabled="projectBusy" @click="renameProject">修改名称</button></div>
    </section>
    <div v-if="works.length" class="collection-controls works-controls">
      <label class="collection-search">查找作品<input v-model="query" type="search" placeholder="标题或正文关键词" /></label>
      <label>排序<select v-model="sort" aria-label="作品排序"><option value="recent">最近修改</option><option value="title">按标题</option><option value="editing">最近编辑位置</option></select></label>
      <p role="status">{{ filteredWorks.length }} / {{ works.length }} 份</p>
    </div>
    <div v-if="error" role="alert" class="panel p-6 text-rose-700"><p>{{ error }}</p><button type="button" class="btn-secondary mt-3" @click="load">重新读取</button></div>
    <div v-if="loading" class="works-loading panel" role="status"><AppIcon name="works" class="h-8 w-8" /><p>正在整理你的稿件…</p></div>
    <section v-else-if="!works.length && !error" class="works-empty" aria-labelledby="first-work-title">
      <div class="empty-paper-scene" aria-hidden="true"><div class="paper-back"></div><div class="empty-paper"><span class="paper-issue">CREATORMIND / MANUSCRIPT</span><AppIcon name="write" class="paper-pen" /><span class="paper-big">第一篇，<br />从这里落笔。</span><span class="paper-line"></span><span class="paper-line short"></span><span class="paper-footer">01 / 待写</span></div></div>
      <div class="empty-work-copy"><p class="works-caption">你的稿件架还空着</p><h3 id="first-work-title">给第一篇文章<br />留一个位置。</h3><p>从一个主题开始，也可以先挑一份资料。<br />正文保存后，就能在这里继续编辑、整理导读。</p><div class="empty-actions"><RouterLink :to="{ name: 'creation' }" class="btn-primary">开始创作<AppIcon name="arrow" class="h-5 w-5" /></RouterLink><RouterLink :to="{ name: 'library' }" class="btn-secondary">先看看素材</RouterLink></div><p class="save-note"><AppIcon name="works" class="h-5 w-5" />写完后，点击编辑器中的“保存到作品”。</p></div>
    </section>
    <div v-else-if="works.length && !filteredWorks.length" class="panel p-8 text-center"><p>当前项目或搜索条件下还没有作品。保存时选择此项目，也可将已有作品归入项目。</p><button type="button" class="btn-secondary mt-4" @click="query = ''">清除关键词</button></div>
    <TransitionGroup v-else-if="filteredWorks.length" name="collection" tag="ul" class="manuscript-grid">
      <li v-for="(work, index) in filteredWorks" :key="work.id" class="manuscript-card">
        <WorkThumbnail :work="work" />
        <div class="manuscript-top"><span class="manuscript-index">{{ String(index + 1).padStart(2, '0') }} /</span><span class="manuscript-count">{{ typeNames[work.kind || 'article'] }} · {{ wordCount(work.content) }} 字</span></div>
        <button type="button" class="manuscript-title" @click="edit(work)"><h3>{{ work.title }}</h3></button>
        <p class="manuscript-excerpt">{{ work.content }}</p>
        <p v-if="locations[work.id]" class="editing-bookmark">↳ 上次停在：{{ locations[work.id].label }}</p>
        <time class="manuscript-time" :datetime="work.updated_at">更新于 {{ new Date(work.updated_at).toLocaleString('zh-CN') }}</time>
        <div class="manuscript-actions"><button type="button" class="btn-primary" @click="edit(work)"><AppIcon name="write" class="h-5 w-5" />继续编辑</button><RouterLink v-if="!work.kind || work.kind === 'article'" :to="{ name: 'guide', query: { workId: work.id } }" class="btn-secondary"><AppIcon name="guide" class="h-5 w-5" />生成导读</RouterLink><RouterLink v-if="!work.kind || work.kind === 'article'" :to="{ name: 'diagrams', query: { workId: work.id } }" class="btn-secondary"><AppIcon name="diagram" class="h-5 w-5" />生成图解</RouterLink><details class="work-more"><summary>更多</summary><button type="button" @click="moving = work">归入项目</button><button type="button" :disabled="!!removing" @click="remove(work)">{{ removing === work.id ? '删除中…' : '删除作品' }}</button></details></div>
      </li>
    </TransitionGroup>
    <SaveWorkDialog v-if="moving" :payload="{ title: moving.title, content: moving.content, kind: moving.kind || 'article', data: moving.data, project_id: moving.project_id }" :work-id="moving.id" @saved="moved" @cancel="moving = undefined" />
    <footer class="works-footnote"><span aria-hidden="true">—</span><p>文章、图解与导读分别保存，放进同一项目，随时继续编辑。</p></footer>
  </div>
</template>

<style scoped>
.project-detail-hero { position:relative; padding:clamp(1.25rem,4vw,3rem); border:1px solid #c9d7bf; background:#f0f5e9; border-radius:0.8rem; }
.project-back { display:inline-block; margin-bottom:1.5rem; color:#5b7750; font-size:1.0625rem; }.project-hero-grid { display:grid; grid-template-columns:minmax(10rem,0.65fr) minmax(0,1.6fr); gap:clamp(1.5rem,4vw,3rem); align-items:center; }.project-cover { display:flex; flex-direction:column; justify-content:space-between; min-height:19rem; padding:1.4rem; border:1px solid #aebe9c; border-left:8px solid #7b9668; background:repeating-linear-gradient(0deg,#e4edda 0 1px,#edf3e5 1px 8px); box-shadow:5px 5px #d0ddc2,10px 10px #e4ebdc; transform:rotate(-2deg); }.project-cover span,.project-cover i { font-size:1rem; font-style:normal; letter-spacing:0.04em; color:#75896a; }.project-cover b { align-self:center; font-size:5rem; font-family:SimSun,serif; color:#4c6740; }.project-summary h2 { font-size:clamp(2rem,4vw,3rem); font-family:SimSun,serif; color:#31482b; margin:0.8rem 0; overflow-wrap:anywhere; }.project-summary > p { font-size:1.1rem; color:#74866a; line-height:1.75; }.project-stats { display:flex; flex-wrap:wrap; gap:1.5rem; margin:1.5rem 0; color:#648255; }.project-stats span { display:flex; align-items:baseline; gap:0.5rem; }.project-stats strong { font:2rem Georgia,serif; }.recent-project-work { margin-top:1.1rem; }.editing-bookmark { padding:0.5rem 0; font-size:1rem; color:#6c8a59; }.folder-cover-letter { display:grid; place-items:center; width:2.8rem; height:3.5rem; border-left:3px solid #9eb88a; background:#e5eedc; box-shadow:2px 2px #c9d7bd; font-family:SimSun,serif; font-size:1.4rem; }.cover-1 { background-color:#f5f1e5; }.cover-2 { background-color:#e9f1ed; }@media(max-width:640px) { .project-hero-grid { grid-template-columns:1fr; }.project-cover { min-height:11rem; max-width:17rem; width:100%; margin:0 auto; }.project-cover b { font-size:3rem; } }

.project-folder { display:flex; align-items:center; gap:0.65rem; max-width:100%; overflow-wrap:anywhere; padding:0.9rem 1.1rem; border:1px solid #d0ddc7; border-top:3px solid #b5cba5; border-radius:0.4rem 0.8rem 0.6rem 0.6rem; background:#f8fbf4; color:#547047; text-align:left; transition:transform 160ms,border-color 160ms; }
.project-folder:hover { transform:translateY(-2px); border-color:#8cae75; }
.project-folder[aria-pressed="true"] { background:#eaf2e1; border-color:#82a26b; box-shadow:inset 0 -2px #82a26b; }
.project-folder span { border-radius:50%; padding:0.1rem 0.5rem; background:#fff; }

.works-room { max-width:78rem; margin:0 auto; display:grid; gap:1.75rem; }
.works-heading { display:flex; flex-wrap:wrap; justify-content:space-between; align-items:end; gap:1.5rem; padding:1rem 0 1.75rem; border-bottom:1px solid #cedbce; }
.works-caption { margin:0; font-size:1rem; letter-spacing:0.06em; color:#63806b; }
.works-heading h2 { margin:0.65rem 0; font-family:'Songti SC',SimSun,serif; font-size:clamp(2.5rem,4vw,3.25rem); color:#263e2d; line-height:1.2; }
.works-intro { margin:0; color:#6a7b6a; font-size:1.1875rem; }
.works-empty { display:grid; grid-template-columns:minmax(0,1fr) minmax(0,1.2fr); align-items:center; gap:clamp(2rem,5vw,5rem); padding:clamp(1.5rem,4vw,3.5rem); border:1px solid #d2dfd0; border-radius:1rem; background:#f1f6ee; }
.empty-paper-scene { position:relative; width:100%; max-width:22rem; margin:1rem auto; perspective:1200px; }
.paper-back { position:absolute; inset:0; border:1px solid #bdceba; background:#dbe7d5; transform:rotate(-5deg); border-radius:0.25rem; }
.empty-paper { position:relative; display:flex; flex-direction:column; min-height:27rem; padding:1.6rem; border:1px solid #ced8c8; border-left:5px solid #b9cbb2; background:#fff; box-shadow:0 12px 30px -22px #284a3240; transform:rotate(2deg); transition:transform 220ms ease; }
.empty-paper-scene:hover .empty-paper { transform:rotate(0); }
.paper-issue { font-size:1rem; letter-spacing:0.06em; color:#799071; overflow-wrap:anywhere; }
.paper-pen { width:2.5rem; height:2.5rem; color:#6c936f; margin-top:2.5rem; }
.paper-big { margin:1rem 0 2rem; font-family:'Songti SC',SimSun,serif; font-size:2rem; font-weight:600; line-height:1.5; color:#36543a; }
.paper-line { height:1px; background:#d9e2d3; margin-bottom:1rem; }
.paper-line.short { width:65%; }
.paper-footer { margin-top:auto; color:#889b7f; font-size:1rem; }
.empty-work-copy h3 { margin:1rem 0; font-family:'Songti SC',SimSun,serif; font-size:clamp(2rem,3vw,2.8rem); line-height:1.4; color:#29432d; }
.empty-work-copy > p:not(.works-caption) { color:#6a7d66; font-size:1.125rem; line-height:1.85; }
.empty-actions { display:flex; flex-wrap:wrap; gap:0.75rem; margin:1.75rem 0; }
.empty-work-copy .save-note { display:flex; align-items:start; gap:0.6rem; padding-top:1.25rem; border-top:1px solid #cedbca; font-size:1.0625rem; }
.save-note svg { flex-shrink:0; margin-top:0.35rem; }
.manuscript-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(min(100%,26rem),1fr)); gap:1.5rem; }
.manuscript-card { display:flex; flex-direction:column; min-width:0; padding:1.5rem; border:1px solid #d4dfce; border-top:3px solid #92ad89; border-radius:0.35rem 0.35rem 0.8rem 0.8rem; background:white; transition:border-color 180ms ease,box-shadow 180ms ease; }
.manuscript-card:hover,.manuscript-card:focus-within { border-color:#9fbd94; box-shadow:0 8px 25px -19px #25442a60; }
.manuscript-top { display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:0.5rem; color:#809477; }
.manuscript-index { font-family:Georgia,serif; font-size:1.8rem; font-style:italic; }
.manuscript-count { font-size:1rem; }
.manuscript-title { text-align:left; margin:1.3rem 0 0.85rem; color:#2b432c; }
.manuscript-title h3 { font-family:'Songti SC',SimSun,serif; font-weight:600; font-size:1.65rem; line-height:1.5; overflow-wrap:anywhere; }
.manuscript-title:hover { color:#237462; }
.manuscript-excerpt { display:-webkit-box; -webkit-line-clamp:4; -webkit-box-orient:vertical; overflow:hidden; white-space:pre-wrap; overflow-wrap:anywhere; min-height:7.4rem; margin:0 0 1.3rem; font-size:1.125rem; line-height:1.85; color:#74806c; }
.manuscript-time { display:block; margin-top:auto; color:#7d8b76; font-size:1rem; }
.manuscript-actions { display:flex; flex-wrap:wrap; align-items:center; gap:0.6rem; margin-top:1rem; padding-top:1rem; border-top:1px solid #e1e7dc; }
.manuscript-actions > button,.manuscript-actions > a { padding:0.6rem 0.8rem; font-size:1.0625rem; }
.work-more { margin-left:auto; font-size:1rem; }
.work-more summary { cursor:pointer; color:#718269; padding:0.5rem; }
.work-more button { padding:0.5rem; color:#a2493d; border:1px solid #e9d4cf; border-radius:0.4rem; }
.works-loading { display:flex; flex-direction:column; align-items:center; gap:1rem; padding:4rem 1rem; color:#6d8266; }
.works-loading svg { animation:works-pulse 1s ease-in-out infinite alternate; }
.works-footnote { display:flex; align-items:start; gap:0.8rem; padding:0 0.25rem; color:#788a6f; font-size:1.0625rem; line-height:1.7; }
.works-footnote p { margin:0; }
@keyframes works-pulse { to { opacity:0.35; } }
@media(max-width:760px) { .works-empty { grid-template-columns:1fr; gap:1.5rem; } .empty-paper-scene { max-width:18rem; } .empty-paper { min-height:22rem; } .paper-pen { margin-top:1.5rem; } .works-heading { align-items:start; } }
</style>
