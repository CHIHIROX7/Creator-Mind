import { createPinia, setActivePinia } from 'pinia'
import { flushPromises, mount } from '@vue/test-utils'
import { beforeEach, expect, it, vi } from 'vitest'
import { useAuthStore } from '@/stores/auth'
import { generateDiagram, type Diagram } from '@/api/diagrams'
import DiagramsView from './DiagramsView.vue'

const routeState = vi.hoisted(() => ({ current: null as null | { query: Record<string, string> } }))
const query = vi.hoisted(() => ({} as Record<string, string>))
vi.mock('vue-router', async () => { const { reactive } = await import('vue'); routeState.current = reactive({ query }); return { useRoute: () => routeState.current, onBeforeRouteLeave: vi.fn(), onBeforeRouteUpdate: vi.fn() } })
vi.mock('@/api/works', () => ({ worksApi: { list: async () => [{ id: 'w', title: '作品标题' }] } }))
vi.mock('@/api/diagrams', async importOriginal => ({
  ...await importOriginal<typeof import('@/api/diagrams')>(),
  generateDiagram: vi.fn(),
}))
vi.mock('@/api/client', async importOriginal => ({
  ...await importOriginal<typeof import('@/api/client')>(),
  api: { listSources: async () => [
    { id: 's', title: '图片', status: 'ready', kind: 'fact' },
    { id: 'p', title: '未就绪', status: 'pending', kind: 'fact' },
  ] },
}))

beforeEach(() => {
  if (routeState.current) routeState.current.query = query
  delete query.sourceId
  query.workId = 'w'
  setActivePinia(createPinia())
  const auth = useAuthStore()
  auth.user = { id: 'test', username: 'diagram_test' }
  auth.status = 'authenticated'
  vi.clearAllMocks()
})

async function openPage() {
  const view = mount(DiagramsView, { global: { stubs: { DiagramPreview: true, RouterLink: true } } })
  await flushPromises()
  return view
}

it('accepts source preselection and excludes pending assets', async () => {
  query.sourceId = 's'
  const view = await openPage()
  expect(view.findComponent({ name: 'SharedMaterialPicker' }).props('modelValue')).toEqual(['s'])
  expect(view.findComponent({ name: 'SharedMaterialPicker' }).text()).not.toContain('未就绪')
  view.unmount()
})

it('keeps evidence attached on reorder, edit and delete', async () => {
  const view = await openPage()
  const data: Diagram = {
    title: '流程', template: 'flowchart', input_type: 'work', input_id: 'w',
    source_title: '作品标题', scope: '全部',
    evidence: [{ id: 'E1', location: '第1行', excerpt: '播种', chunk_id: null }],
    nodes: ['播种', '浇水'].map((text, i) => ({
      order: i + 1, text, status: 'supported', time: null, evidence_ids: ['E' + (i + 1)],
    })),
  }
  vi.mocked(generateDiagram).mockResolvedValueOnce(data)
  await view.get('form').trigger('submit')
  await flushPromises()
  expect(generateDiagram).toHaveBeenCalledWith(expect.objectContaining({ input_id: 'w' }), expect.any(AbortSignal))
  await view.get('article textarea').setValue('播下种子')
  await view.get('button[aria-label="下移节点 1"]').trigger('click')
  const second = view.findAll('article')[1]
  expect(second.text()).toContain('待核对')
  expect(second.text()).toContain('E1')
  expect(second.get('textarea').element.value).toBe('播下种子')
  await view.get('button[aria-label="删除节点 1"]').trigger('click')
  expect(view.findAll('article')).toHaveLength(1)
  expect(view.get('article strong').text()).toBe('节点 1')
  useAuthStore().invalidate()
  await flushPromises()
  expect(view.findAll('article')).toHaveLength(0)
  view.unmount()
})

it.each(['success', 'error'])('ignores obsolete %s and finally after changing the source', async outcome => {
  const view = await openPage()
  const signals: AbortSignal[] = []
  let resolveOld!: (data: Diagram) => void
  let rejectOld!: (error: Error) => void
  let resolveNew!: (data: Diagram) => void
  vi.mocked(generateDiagram).mockImplementationOnce((_, signal) => {
    signals.push(signal!)
    return new Promise((resolve, reject) => { resolveOld = resolve; rejectOld = reject })
  }).mockImplementationOnce((_, signal) => {
    signals.push(signal!)
    return new Promise(resolve => { resolveNew = resolve })
  })
  await view.get('form').trigger('submit')
  await flushPromises()
  routeState.current!.query = { sourceId: 's' }
  await flushPromises()
  expect(signals[0].aborted).toBe(true)
  expect(view.findComponent({ name: 'SharedMaterialPicker' }).props('modelValue')).toEqual(['s'])
  await view.get('form').trigger('submit')
  await flushPromises()
  const old: Diagram = { title: '旧图解', template: 'flowchart', input_id: 'w', input_type: 'work', source_title: '作品标题', scope: '全部', evidence: [], nodes: [{order:1,text:'节点',time:null,status:'needs_review',evidence_ids:[]}] }
  if (outcome === 'success') resolveOld(old)
  else rejectOld(new Error('旧请求错误'))
  await flushPromises()
  expect(view.text()).not.toContain('旧请求错误')
  expect(view.findComponent({ name: 'DiagramPreview' }).exists()).toBe(false)
  expect(view.get('fieldset').attributes('disabled')).toBeDefined()
  resolveNew({ ...old, title: '新图解', input_type: 'source', input_id: 's' })
  await flushPromises()
  expect(view.findComponent({ name: 'DiagramPreview' }).props('diagram').input_id).toBe('s')
  expect(view.get('fieldset').attributes('disabled')).toBeUndefined()
  view.unmount()
})


it('submits personal and shared materials together without importing shared cards', async () => {
  query.sourceId = 's'
  const view = await openPage()
  const picker = view.findComponent({ name: 'SharedMaterialPicker' })
  picker.vm.$emit('update:modelValue', ['s', 'music-rhythm'])
  await flushPromises()
  vi.mocked(generateDiagram).mockResolvedValueOnce({ title: '联合图解', template: 'outline', input_type: 'source', input_id: 's', additional_inputs: [{ input_type: 'shared', input_id: 'music-rhythm' }], source_title: '两份资料', scope: '联合分析', evidence: [], nodes: [] })
  await view.get('form').trigger('submit')
  await flushPromises()
  expect(generateDiagram).toHaveBeenCalledWith(expect.objectContaining({ input_type: 'source', input_id: 's', additional_inputs: [{ input_type: 'shared', input_id: 'music-rhythm' }] }), expect.any(AbortSignal))
  expect(picker.props('modelValue')).toEqual(['s', 'music-rhythm'])
  view.unmount()
})
