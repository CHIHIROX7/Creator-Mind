import { createPinia, setActivePinia } from 'pinia'
import { defineComponent } from 'vue'
import { flushPromises, mount, type VueWrapper } from '@vue/test-utils'
import { createMemoryHistory, createRouter, RouterView } from 'vue-router'
import { afterEach, beforeEach, expect, it, vi } from 'vitest'
import { worksApi, type Work } from '@/api/works'
import { generateDiagram, type Diagram } from '@/api/diagrams'
import { authApi } from '@/api/auth'
import { useAuthStore } from '@/stores/auth'
import DiagramsView from './DiagramsView.vue'

vi.mock('@/api/diagrams', () => ({
  generateDiagram: vi.fn(),
  diagramNodeShapes: [
    { value: 'rounded', label: '圆角框' }, { value: 'pill', label: '胶囊形' },
    { value: 'diamond', label: '菱形' }, { value: 'hexagon', label: '六边形' },
    { value: 'document', label: '文档形' },
  ],
}))
const data: Diagram = { title: '准备与检查', input_type: 'work', input_id: 'article', template: 'flowchart', source_title: '文章', scope: '全部', evidence: [], nodes: [{ order: 1, text: '准备', time: null, evidence_ids: [], status: 'needs_review' }] }
const saved: Work = { id: 'saved', title: data.title, content: '准备', kind: 'diagram', data, project_id: 'project', created_at: '', updated_at: '' }
let view: VueWrapper
let router: ReturnType<typeof createRouter>
let auth: ReturnType<typeof useAuthStore>
beforeEach(async () => {
  vi.stubGlobal('BroadcastChannel', undefined)
  const pinia = createPinia()
  setActivePinia(pinia)
  auth = useAuthStore()
  auth.user = { id: 'user', username: '测试' }
  auth.status = 'authenticated'
  vi.spyOn(worksApi, 'list').mockResolvedValue([{ ...saved, id: 'article', kind: 'article', data: null }])
  vi.spyOn(worksApi, 'get').mockImplementation(async () => structuredClone(saved))
  vi.spyOn(worksApi, 'projects').mockResolvedValue([{ id: 'project', title: '专题', created_at: '' }])
  vi.spyOn(worksApi, 'create').mockImplementation(async (title, content, details) => ({ ...saved, ...details, title, content }))
  vi.spyOn(worksApi, 'update').mockImplementation(async (_id, title, content, details) => ({ ...saved, ...details, title, content }))
  vi.mocked(generateDiagram).mockImplementation(async () => structuredClone(data))
  router = createRouter({ history: createMemoryHistory(), routes: [{ path: '/diagrams', component: DiagramsView }, { path: '/works', component: defineComponent({ template: '<p>作品库</p>' }) }] })
  await router.push('/diagrams?workId=article')
  view = mount(RouterView, { global: { plugins: [pinia, router], stubs: { DiagramPreview: true } } })
  await flushPromises()
})
afterEach(() => { view?.unmount(); auth.$dispose(); vi.restoreAllMocks(); vi.unstubAllGlobals() })
async function generate() { await view.get('form').trigger('submit'); await flushPromises() }
function button(label: string) { return view.findAll('button').find(button => button.text() === label)! }

it('blocks navigation, permits cancelling and then discarding without saving', async () => {
  await generate()
  const first = router.push('/works')
  await flushPromises()
  expect(view.get('dialog').text()).toContain('离开前')
  await button('继续编辑').trigger('click')
  await first
  expect(router.currentRoute.value.path).toBe('/diagrams')
  const second = router.push('/works')
  await flushPromises()
  await button('不保存并离开').trigger('click')
  await second
  expect(router.currentRoute.value.path).toBe('/works')
  expect(worksApi.create).not.toHaveBeenCalled()
})

it('saves the editable snapshot into the selected project before leaving', async () => {
  await generate()
  const navigation = router.push('/works')
  await flushPromises()
  await view.get('dialog select').setValue('project')
  await view.get('dialog form').trigger('submit')
  await flushPromises()
  await navigation
  expect(worksApi.create).toHaveBeenCalledWith(data.title, '准备', expect.objectContaining({ kind: 'diagram', project_id: 'project', data }))
  expect(router.currentRoute.value.path).toBe('/works')
})

it('retains edits and blocks leaving when saving fails', async () => {
  vi.mocked(worksApi.create).mockRejectedValueOnce(new Error('保存服务暂时不可用'))
  await generate()
  const navigation = router.push('/works')
  await flushPromises()
  await view.get('dialog form').trigger('submit')
  await flushPromises()
  expect(view.get('dialog').text()).toContain('保存服务暂时不可用')
  expect(view.get<HTMLTextAreaElement>('textarea[aria-label="节点文字 1"]').element.value).toBe('准备')
  expect(router.currentRoute.value.path).toBe('/diagrams')
  await button('继续编辑').trigger('click')
  await navigation
})

it('reopens saved nodes without a model call, updates in place and only prompts after an edit', async () => {
  await router.push('/diagrams?savedWorkId=saved')
  await flushPromises()
  expect(view.get<HTMLTextAreaElement>('textarea[aria-label="节点文字 1"]').element.value).toBe('准备')
  expect(generateDiagram).not.toHaveBeenCalled()
  await view.get<HTMLTextAreaElement>('textarea[aria-label="节点文字 1"]').setValue('准备新资料')
  const navigation = router.push('/works')
  await flushPromises()
  await view.get('dialog form').trigger('submit')
  await flushPromises()
  await navigation
  expect(worksApi.update).toHaveBeenCalledWith('saved', data.title, '准备新资料', expect.objectContaining({ project_id: 'project' }))
  expect(worksApi.create).not.toHaveBeenCalled()
})

it('lets each node choose a shape and saves that choice with the diagram', async () => {
  await generate()
  await view.get('button[aria-label="菱形"]').trigger('click')
  expect(view.get('button[aria-label="菱形"]').attributes('aria-pressed')).toBe('true')
  const navigation = router.push('/works')
  await flushPromises()
  await view.get('dialog form').trigger('submit')
  await flushPromises()
  await navigation
  expect(worksApi.create).toHaveBeenCalledWith(data.title, '准备', expect.objectContaining({
    data: expect.objectContaining({ nodes: [expect.objectContaining({ shape: 'diamond' })] }),
  }))
})

it('offers the same save decision before logout and warns on browser unload', async () => {
  vi.spyOn(authApi, 'logout').mockResolvedValue()
  await generate()
  const event = new Event('beforeunload', { cancelable: true })
  window.dispatchEvent(event)
  expect(event.defaultPrevented).toBe(true)
  const logout = auth.logout()
  await flushPromises()
  expect(auth.authenticated).toBe(true)
  expect(authApi.logout).not.toHaveBeenCalled()
  await button('继续编辑').trigger('click')
  await logout
  expect(auth.authenticated).toBe(true)
})
