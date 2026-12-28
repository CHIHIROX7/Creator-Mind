import { createPinia, setActivePinia } from 'pinia'
import { flushPromises, mount, type VueWrapper } from '@vue/test-utils'
import { createMemoryHistory, createRouter, RouterView } from 'vue-router'
import { afterEach, expect, it, vi } from 'vitest'
import { worksApi, type Work } from '@/api/works'
import { useAuthStore } from '@/stores/auth'
import { rememberEditing } from '@/utils/editingHistory'
import WorksView from './WorksView.vue'

let view: VueWrapper
let auth: ReturnType<typeof useAuthStore>
afterEach(() => { view?.unmount(); auth?.$dispose(); vi.restoreAllMocks(); localStorage.clear() })
async function open(id: string) {
  const pinia = createPinia(); setActivePinia(pinia)
  auth = useAuthStore(); auth.user = { id: 'owner', username: 'owner' }; auth.status = 'authenticated'
  const article: Work = { id: 'a', title: '本项目文章', content: '正文', kind: 'article', project_id: 'p', created_at: '2026-01-01T00:00:00Z', updated_at: '2026-01-01T00:00:00Z' }
  const diagram = { ...article, id: 'd', title: '本项目图解', kind: 'diagram' as const, data: { title: '图解', template: 'flowchart' as const, input_type: 'work' as const, input_id: 'a', source_title: '正文', scope: '全部', nodes: [{ order: 1, text: '准备', time: null, evidence_ids: [], status: 'needs_review' as const }], evidence: [] } }
  vi.spyOn(worksApi, 'list').mockResolvedValue([article, diagram, { ...article, id: 'other', title: '另一项目文章', project_id: 'other' }])
  vi.spyOn(worksApi, 'projects').mockResolvedValue([{ id: 'p', title: '城市阅读', created_at: '' }])
  rememberEditing('owner', 'd', 0, '节点 1')
  const router = createRouter({ history: createMemoryHistory(), routes: [
    { path: '/projects/:projectId', name: 'project-detail', component: WorksView },
    { path: '/works', name: 'works', component: WorksView },
    ...['creation', 'diagrams', 'guide'].map(name => ({ path: '/' + name, name, component: { template: '<p>编辑页</p>' } })),
  ] })
  await router.push('/projects/' + id)
  view = mount(RouterView, { global: { plugins: [pinia, router] } }); await flushPromises()
  return router
}
it('shows only this project, previews types and resumes the last node', async () => {
  const router = await open('p')
  expect(view.text()).toContain('城市阅读')
  expect(view.text()).not.toContain('另一项目文章')
  expect(view.findAll('.work-thumbnail')).toHaveLength(2)
  const create = view.findAll('a').find(link => link.text().includes('在此项目写文章'))!
  expect(create.attributes('href')).toContain('projectId=p')
  await view.findAll('button').find(button => button.text() === '继续最近的编辑')!.trigger('click')
  await flushPromises()
  expect(router.currentRoute.value.name).toBe('diagrams')
  expect(router.currentRoute.value.query).toEqual({ savedWorkId: 'd', nodeIndex: '0' })
})
it('provides an unavailable state without showing another project’s contents', async () => {
  await open('missing')
  expect(view.text()).toContain('项目不存在或当前账号无权访问')
  expect(view.findAll('.manuscript-card')).toHaveLength(0)
})
