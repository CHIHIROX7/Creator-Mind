import { createPinia, setActivePinia } from 'pinia'
import { flushPromises, mount } from '@vue/test-utils'
import { routeLocationKey } from 'vue-router'
import { beforeEach, expect, it, vi } from 'vitest'
import { api, request } from '@/api/client'
import { useAuthStore } from '@/stores/auth'
import CreationView from './CreationView.vue'

vi.mock('@/api/client', async importOriginal => ({
  ...await importOriginal<typeof import('@/api/client')>(), request: vi.fn(),
  api: { listSources: vi.fn() },
}))

function mountCreation() {
  return mount(CreationView, {
    global: { provide: { [routeLocationKey]: { query: {} } } },
  })
}

const source = { evidence_id: 'E1', source_id: 'source-1', chunk_id: 'chunk-1',
  title: '场馆年报', excerpt: '青禾图书馆于2024年开放。', page_number: 3,
  start_offset: 0, end_offset: 15 }
const completed = { status: 'completed', current_step: 'verification',
  draft: '青禾图书馆于2024年开放。[1]', sources: [source], verification: {
    status: 'verified', verification_notes: [{ status: 'verified', claim: source.excerpt,
      message: '资料片段中有相同表述，请结合原文上下文判断。', evidence_ids: ['E1'] }],
  } }

beforeEach(() => {
  vi.clearAllMocks()
  vi.spyOn(window, 'confirm').mockReturnValue(true)
  setActivePinia(createPinia())
  const auth = useAuthStore()
  auth.user = { id: 'user-a', username: 'user_a' }
  auth.status = 'authenticated'
  vi.mocked(request).mockResolvedValue(completed)
  vi.mocked(api.listSources).mockResolvedValue([])
})

it('runs with selected materials and displays evidence, verification and plain text draft', async () => {
  vi.mocked(api.listSources).mockResolvedValue([{ id: 'source-1', title: '场馆年报',
    kind: 'fact', status: 'ready' }] as Awaited<ReturnType<typeof api.listSources>>)
  const view = mountCreation()
  try {
    await view.get('#article-title').setValue('青禾图书馆')
    await flushPromises()
    await view.get('select').setValue('selected')
    await flushPromises()
    view.findComponent({ name: 'SharedMaterialPicker' }).vm.$emit('update:modelValue', ['source-1'])
    await flushPromises()
    await view.get('[aria-label="检索方式"]').setValue('semantic')
    await view.get('form').trigger('submit')
    await flushPromises()
    const body = JSON.parse(vi.mocked(request).mock.calls.find(call => call[0] === '/workflow/jobs')![1]!.body as string)
    expect(body).toMatchObject({ use_sources: true, source_ids: ['source-1'], mode: 'semantic' })
    expect(view.text()).toContain('有证据支持')
    expect(view.text()).toContain('第 3 页')
    expect(view.get('blockquote').text()).toBe(source.excerpt)
    expect(view.get('.ProseMirror').text()).toContain(completed.draft)
    expect(view.text()).toContain('编辑后的正文需重新核查')
  } finally { view.unmount(); useAuthStore().$dispose() }
})

it('shows an unverified draft when no evidence is returned', async () => {
  vi.mocked(request).mockResolvedValue({ ...completed, sources: [], verification: {
    status: 'not_verified', verification_notes: [{ status: 'not_verified', message: '没有来源' }],
  } })
  const view = mountCreation()
  try {
    await view.get('#article-title').setValue('青禾图书馆')
    await view.get('form').trigger('submit')
    await flushPromises()
    expect(view.text()).toContain('当前资料无法核实')
    expect(view.text()).toContain('未找到相关资料')
  } finally { view.unmount(); useAuthStore().$dispose() }
})

it('preserves a generated draft after verification failure and allows retry', async () => {
  vi.mocked(request).mockResolvedValue({ ...completed, status: 'failed',
    error_message: '草稿已生成，但核查失败', verification: {
      status: 'not_verified', verification_notes: [],
    } })
  const view = mountCreation()
  try {
    await view.get('#article-title').setValue('青禾图书馆')
    await view.get('form').trigger('submit')
    await flushPromises()
    expect(view.get('[role="alert"]').text()).toContain('核查失败')
    expect(view.get('.ProseMirror').text()).toContain(completed.draft)
    expect(view.get('form button').attributes('disabled')).toBeUndefined()
  } finally { view.unmount(); useAuthStore().$dispose() }
})

it('blocks duplicate submissions and drops results after authentication expires', async () => {
  let finish!: (value: typeof completed) => void
  vi.mocked(request).mockImplementation(() => new Promise(resolve => { finish = resolve }))
  const view = mountCreation()
  try {
    await view.get('#article-title').setValue('青禾图书馆')
    await view.get('form').trigger('submit')
    await view.get('form').trigger('submit')
    expect(request).toHaveBeenCalledTimes(1)
    expect(view.text()).toContain('正在生成文章')
    useAuthStore().invalidate()
    finish(completed)
    await flushPromises()
    expect(view.text()).not.toContain(completed.draft)
    expect(view.find('[aria-label="资料与核查"]').exists()).toBe(false)
  } finally { view.unmount(); useAuthStore().$dispose() }
})


it('offers useful topics without sending a model request', async () => {
  const view = mountCreation()
  try {
    await flushPromises()
    expect(view.get('button[type="submit"]').attributes('disabled')).toBeDefined()
    await view.findAll('button').find(button => button.text().includes('给小学生解释彩虹'))!.trigger('click')
    expect((view.get('#article-title').element as HTMLTextAreaElement).value).toContain('彩虹')
    expect(view.get('button[type="submit"]').attributes('disabled')).toBeUndefined()
    expect(request).not.toHaveBeenCalled()
  } finally { view.unmount(); useAuthStore().$dispose() }
})

it('copies the edited article and confirms before replacing existing text', async () => {
  const copy = vi.fn().mockResolvedValue(undefined)
  const clipboardDescriptor = Object.getOwnPropertyDescriptor(navigator, 'clipboard')
  Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: copy } })
  const view = mountCreation()
  try {
    await view.get('#article-title').setValue('青禾图书馆')
    await view.get('form').trigger('submit')
    await flushPromises()
    await view.findAll('button').find(button => button.text() === '复制正文')!.trigger('click')
    await flushPromises()
    expect(copy).toHaveBeenCalledWith(expect.stringContaining(completed.draft))
    expect(view.text()).toContain('正文已复制')
    vi.mocked(window.confirm).mockReturnValueOnce(false)
    await view.get('form').trigger('submit')
    expect(request).toHaveBeenCalledTimes(1)
    expect(view.get('.ProseMirror').text()).toContain(completed.draft)
  } finally {
    view.unmount(); useAuthStore().$dispose()
    if (clipboardDescriptor) Object.defineProperty(navigator, 'clipboard', clipboardDescriptor)
    else Reflect.deleteProperty(navigator, 'clipboard')
  }
})

it('restores a queued article after reopening and imports the evidence with its draft', async () => {
  const job = { id: 'job-1', topic: '青禾图书馆', attempt: 1, status: 'queued' }
  const done = { ...job, ...completed, has_draft: true }
  vi.mocked(request).mockResolvedValueOnce(job).mockResolvedValueOnce([job])
    .mockResolvedValueOnce([done]).mockResolvedValueOnce(done)
  const first = mount(CreationView)
  try {
    await flushPromises()
    await first.get('#article-title').setValue(job.topic)
    await first.get('form').trigger('submit')
    await flushPromises()
    expect(first.text()).toContain('排队中')
  } finally { first.unmount() }
  const view = mount(CreationView)
  try {
    await flushPromises()
    const button = (name: string) => view.findAll('button').find(b => b.text() === name)!
    await button('我的创作任务').trigger('click')
    await flushPromises()
    await button('导入正文').trigger('click')
    await flushPromises()
    expect(view.get('.ProseMirror').text()).toContain(completed.draft)
    expect(view.get('blockquote').text()).toContain(source.excerpt)
    expect(view.text()).toContain('有证据支持')
  } finally { view.unmount(); useAuthStore().$dispose() }
})
