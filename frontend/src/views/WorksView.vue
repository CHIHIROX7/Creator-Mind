<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import AppIcon from '@/components/AppIcon.vue'
import { useRouter } from 'vue-router'
import { worksApi, type Work, type Project } from '@/api/works'
import { useAuthStore } from '@/stores/auth'
import { useDraftsStore } from '@/stores/drafts'
import SaveWorkDialog from '@/components/SaveWorkDialog.vue'

const router = useRouter()
const auth = useAuthStore()
const drafts = useDraftsStore()
const works = ref<Work[]>([])
const loading = ref(true)
const error = ref('')
const removing = ref('')
const query = ref('')
const sort = ref('recent')
const projects = ref<Project[]>([])
const selectedProject = ref('all')
const newProject = ref('')
const projectBusy = ref(false)
const moving = ref<Work>()
const typeNames = { article: '文章', diagram: '知识图解', guide: '互动导读' }
const currentProject = computed(() => projects.value.find(project => project.id === selectedProject.value))
async function createProject() {
  if (projectBusy.value || !newProject.value.trim()) return
  projectBusy.value = true
  error.value = ''
  try { const project = await worksApi.createProject(newProject.value.trim()); projects.value.unshift(project); selectedProject.value = project.id; newProject.value = '' }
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
    .sort((a, b) => sort.value === 'title' ? a.title.localeCompare(b.title, 'zh-CN') : Date.parse(b.updated_at) - Date.parse(a.updated_at))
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
  }
  catch (err) { error.value = err instanceof Error ? err.message : '作品暂时无法读取。' }
  finally { loading.value = false }
}

function edit(work: Work) {
  if (work.kind === 'diagram' || work.kind === 'guide') {
    void router.push({ name: work.kind === 'diagram' ? 'diagrams' : 'guide', query: { savedWorkId: work.id } })
    return
  }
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
  <div class="works-room">
    <header class="works-heading">
      <div><p class="works-caption">稿件归档 / {{ loading ? '正在读取' : works.length + ' 份已保存' }}</p><h2>我的作品</h2><p class="works-intro">一个创作项目，收好文章、图解与导读。</p></div>
      <RouterLink :to="{ name: 'creation' }" class="btn-primary"><AppIcon name="write" class="h-5 w-5" />写一篇新文章</RouterLink>
    </header>
    <section class="project-shelf panel p-5" aria-label="创作项目">
      <div class="flex flex-wrap items-end justify-between gap-4"><div><p class="works-caption">PROJECTS / 创作项目</p><h3 class="mt-2 text-xl font-semibold">按主题收好每一份创作</h3></div><form class="flex flex-wrap gap-2" @submit.prevent="createProject"><input v-model="newProject" aria-label="新项目名称" class="rounded-lg border p-2" maxlength="100" required placeholder="新项目名称" /><button class="btn-primary" :disabled="projectBusy">新建项目</button></form></div>
      <div class="mt-5 flex flex-wrap gap-3"><button type="button" class="project-folder" :aria-pressed="selectedProject === 'all'" @click="selectedProject = 'all'">全部作品 <span>{{ works.length }}</span></button><button type="button" class="project-folder" :aria-pressed="selectedProject === 'unfiled'" @click="selectedProject = 'unfiled'">未归入项目</button><button v-for="project in projects" :key="project.id" type="button" class="project-folder" :aria-pressed="selectedProject === project.id" @click="selectedProject = project.id"><svg aria-hidden="true" viewBox="0 0 24 24" class="h-6 w-6" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M3 7V5h7l2 2h9v13H3Z" /></svg>{{ project.title }}<span>{{ works.filter(work => work.project_id === project.id).length }}</span></button></div>
      <div v-if="currentProject" class="mt-4 flex items-center gap-3"><span>{{ currentProject.title }}</span><button type="button" class="text-brand-700 underline" :disabled="projectBusy" @click="renameProject">修改名称</button></div>
    </section>
    <div v-if="works.length" class="collection-controls works-controls">
      <label class="collection-search">查找作品<input v-model="query" type="search" placeholder="标题或正文关键词" /></label>
      <label>排序<select v-model="sort" aria-label="作品排序"><option value="recent">最近修改</option><option value="title">按标题</option></select></label>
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
        <div class="manuscript-top"><span class="manuscript-index">{{ String(index + 1).padStart(2, '0') }} /</span><span class="manuscript-count">{{ typeNames[work.kind || 'article'] }} · {{ wordCount(work.content) }} 字</span></div>
        <button type="button" class="manuscript-title" @click="edit(work)"><h3>{{ work.title }}</h3></button>
        <p class="manuscript-excerpt">{{ work.content }}</p>
        <time class="manuscript-time" :datetime="work.updated_at">更新于 {{ new Date(work.updated_at).toLocaleString('zh-CN') }}</time>
        <div class="manuscript-actions"><button type="button" class="btn-primary" @click="edit(work)"><AppIcon name="write" class="h-5 w-5" />继续编辑</button><RouterLink v-if="!work.kind || work.kind === 'article'" :to="{ name: 'guide', query: { workId: work.id } }" class="btn-secondary"><AppIcon name="guide" class="h-5 w-5" />生成导读</RouterLink><RouterLink v-if="!work.kind || work.kind === 'article'" :to="{ name: 'diagrams', query: { workId: work.id } }" class="btn-secondary"><AppIcon name="diagram" class="h-5 w-5" />生成图解</RouterLink><details class="work-more"><summary>更多</summary><button type="button" @click="moving = work">归入项目</button><button type="button" :disabled="!!removing" @click="remove(work)">{{ removing === work.id ? '删除中…' : '删除作品' }}</button></details></div>
      </li>
    </TransitionGroup>
    <SaveWorkDialog v-if="moving" :payload="{ title: moving.title, content: moving.content, kind: moving.kind || 'article', data: moving.data, project_id: moving.project_id }" :work-id="moving.id" @saved="moved" @cancel="moving = undefined" />
    <footer class="works-footnote"><span aria-hidden="true">—</span><p>文章、图解与导读分别保存，放进同一项目，随时继续编辑。</p></footer>
  </div>
</template>

<style scoped>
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
