import { createPinia, setActivePinia } from 'pinia'
import { flushPromises, mount } from '@vue/test-utils'
import { beforeEach, expect, it, vi } from 'vitest'
import { useAuthStore } from '@/stores/auth'
import { generateDiagram, type Diagram } from '@/api/diagrams'
import DiagramsView from './DiagramsView.vue'

const query = vi.hoisted(() => ({} as Record<string, string>))
vi.mock('vue-router', () => ({ useRoute: () => ({ query }) }))
vi.mock('@/api/works', () => ({ worksApi: { list: async () => [{ id: 'w', title: '作品标题' }] } }))
vi.mock('@/api/diagrams', () => ({ generateDiagram: vi.fn() }))
vi.mock('@/api/client', async importOriginal => ({
  ...await importOriginal<typeof import('@/api/client')>(),
  api: { listSources: async () => [
    { id: 's', title: '图片', status: 'ready', kind: 'fact' },
    { id: 'p', title: '未就绪', status: 'pending', kind: 'fact' },
  ] },
}))

beforeEach(() => {
  delete query.sourceId
  query.workId = 'w'
  setActivePinia(createPinia())
  const auth = useAuthStore()
  auth.user = { id: 'test', username: 'diagram_test' }
  auth.status = 'authenticated'
  vi.clearAllMocks()
})

async function openPage() {
  const view = mount(DiagramsView, { global: { stubs: { DiagramPreview: true } } })
  await flushPromises()
  return view
}

it('accepts source preselection and excludes pending assets', async () => {
  query.sourceId = 's'
  const view = await openPage()
  expect(view.get('select').element.value).toBe('s')
  expect(view.get('option[value="p"]').attributes('disabled')).toBeDefined()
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
  await view.findAll('article button')[1].trigger('click')
  const second = view.findAll('article')[1]
  expect(second.text()).toContain('待核对')
  expect(second.text()).toContain('E1')
  expect(second.get('textarea').element.value).toBe('播下种子')
  await view.findAll('article button')[2].trigger('click')
  expect(view.findAll('article')).toHaveLength(1)
  expect(view.get('article strong').text()).toBe('节点 1')
  useAuthStore().invalidate()
  await flushPromises()
  expect(view.findAll('article')).toHaveLength(0)
  view.unmount()
})
