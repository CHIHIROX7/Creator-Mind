<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { worksApi, type Project, type Work, type WorkPayload } from '@/api/works'

const props = defineProps<{ payload: WorkPayload; workId?: string; leaving?: boolean }>()
const emit = defineEmits<{ saved: [work: Work]; cancel: []; discard: [] }>()
const dialog = ref<HTMLDialogElement>()
const projects = ref<Project[]>([])
const title = ref(props.payload.title)
const projectId = ref(props.payload.project_id ?? '')
const newTitle = ref('')
const loading = ref(true)
const saving = ref(false)
const error = ref('')

async function load() {
  loading.value = true
  error.value = ''
  try { projects.value = await worksApi.projects() }
  catch { error.value = '项目列表读取失败，请重试。' }
  finally { loading.value = false }
}
async function save() {
  if (saving.value || loading.value || !title.value.trim()) return
  saving.value = true
  error.value = ''
  try {
    if (projectId.value === 'new') {
      if (!newTitle.value.trim()) { error.value = '请填写项目名称。'; return }
      const project = await worksApi.createProject(newTitle.value.trim())
      projects.value.unshift(project)
      projectId.value = project.id
    }
    const { title: _title, content, ...details } = props.payload
    const payload = { ...details, project_id: projectId.value || null }
    if (payload.kind === 'diagram' && payload.data && 'nodes' in payload.data) {
      payload.data = { ...payload.data, title: title.value.trim() }
    }
    const result = props.workId
      ? await worksApi.update(props.workId, title.value.trim(), content, payload)
      : await worksApi.create(title.value.trim(), content, payload)
    emit('saved', result)
  } catch (e) { error.value = e instanceof Error ? e.message : '保存失败，请重试。' }
  finally { saving.value = false }
}
onMounted(() => { dialog.value?.showModal?.(); void load() })
</script>

<template>
  <dialog ref="dialog" class="save-work-dialog" aria-labelledby="save-work-heading" @cancel.prevent="!saving && emit('cancel')">
    <form class="space-y-5" @submit.prevent="save">
      <div><p class="text-brand-700">创作归档 / 保存到作品</p><h2 id="save-work-heading" class="mt-2 text-2xl font-semibold">{{ leaving ? '离开前，保存这份修改吗？' : '把内容放进创作项目' }}</h2><p class="mt-2 text-ink-500">文章、图解和导读可以放在同一项目中，之后继续编辑。</p></div>
      <fieldset :disabled="saving || loading" class="space-y-4">
        <label class="block">作品名称<input v-model="title" class="mt-2 w-full rounded-lg border p-3" required maxlength="255" autofocus /></label>
        <label class="block">所属项目<select v-model="projectId" class="mt-2 w-full rounded-lg border p-3"><option value="">暂不归入项目</option><option v-for="project in projects" :key="project.id" :value="project.id">{{ project.title }}</option><option value="new">＋ 新建创作项目</option></select></label>
        <label v-if="projectId === 'new'" class="block">新项目名称<input v-model="newTitle" class="mt-2 w-full rounded-lg border p-3" required maxlength="100" placeholder="例如：城市图书馆专题" /></label>
      </fieldset>
      <p v-if="loading" role="status">正在读取项目…</p><div v-if="error" role="alert" class="text-rose-700">{{ error }} <button v-if="!projects.length" type="button" class="underline" :disabled="saving" @click="load">重新读取</button></div>
      <div class="flex flex-wrap justify-end gap-3"><button v-if="leaving" type="button" class="btn-secondary" :disabled="saving" @click="emit('discard')">不保存并离开</button><button type="button" class="btn-secondary" :disabled="saving" @click="emit('cancel')">{{ leaving ? '继续编辑' : '取消' }}</button><button type="submit" class="btn-primary" :disabled="saving || loading">{{ saving ? '正在保存…' : leaving ? '保存并离开' : '保存到作品' }}</button></div>
    </form>
  </dialog>
</template>

<style scoped>
.save-work-dialog { width:min(36rem,calc(100vw - 2rem)); max-height:90vh; overflow:auto; padding:clamp(1.25rem,3vw,2rem); border:1px solid #cbdac6; border-top:4px solid #769568; border-radius:1rem; color:#263e2d; font-size:1.0625rem; box-shadow:0 24px 80px #183c3030; }
.save-work-dialog::backdrop { background:#12332966; backdrop-filter:blur(4px); }
</style>
