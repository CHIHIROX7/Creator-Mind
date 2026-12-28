import { flushPromises, mount, type VueWrapper } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { useAuthStore } from '@/stores/auth'
import { createMemoryHistory, createRouter } from 'vue-router'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { api, type Source } from '@/api/client'
import { guidesApi, type GuideCard, type GuideVerification } from '@/api/guides'
import { worksApi } from '@/api/works'
import GuideView from './GuideView.vue'

const source: Source = {
  id: 'source-1', title: '场馆年报', filename: 'report.pdf', content_type: 'application/pdf',
  kind: 'fact', status: 'ready', version: 1, size_bytes: 1024, source_url: null,
  error: null, created_at: '2026-11-01T00:00:00Z', updated_at: '2026-11-01T00:00:00Z',
}

const verified: GuideVerification = { status: 'verified', verification_notes: [] }

const card: GuideCard = {
  status: 'completed',
  failed_step: null,
  question: '图书馆何时开放？',
  paragraph_index: 1,
  paragraph_text: '第二段介绍开放时间。',
  short_answer: '2024 年开放。',
  explanation: '场馆年报记载图书馆于 2024 年开放。',
  evidence: [{
    evidence_id: 'E1', source_id: source.id, chunk_id: 'chunk-1', title: source.title,
    excerpt: '青禾图书馆于 2024 年开放。', page_number: 3, section: null, origin: 'document',
  }],
  verification: verified,
  error_message: null,
}

function testRouter() {
  return createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/guide', name: 'guide', component: GuideView },
      { path: '/creation', name: 'creation', component: { template: '<div />' } },
    ],
  })
}

describe('interactive knowledge guide', () => {
  let wrapper: VueWrapper | undefined
  let router: ReturnType<typeof testRouter> | undefined

  afterEach(() => {
    wrapper?.unmount()
    wrapper = undefined
    vi.restoreAllMocks()
  })

  async function openGuide() {
    localStorage.clear()
    const pinia = createPinia()
    setActivePinia(pinia)
    const auth = useAuthStore()
    auth.user = { id: 'guide-test', username: 'guide' }
    auth.status = 'authenticated'
    vi.spyOn(api, 'listSources').mockResolvedValue([source])
    vi.spyOn(worksApi, 'list').mockResolvedValue([{
      id: 'work-1', title: '青禾图书馆', content: '第一段。\n\n第二段介绍开放时间。',
      created_at: '2026-11-01T00:00:00Z', updated_at: '2026-11-01T00:00:00Z',
    }])
    router = testRouter()
    await router.push({ name: 'guide' })
    await router.isReady()
    wrapper = mount(GuideView, {
      global: { plugins: [pinia, router], stubs: { SourcePreview: true } },
    })
    await flushPromises()
    return wrapper
  }

  it('generates cards, marks edited explanations for review, and rechecks them', async () => {
    const view = await openGuide()
    vi.spyOn(guidesApi, 'generate').mockResolvedValue({
      status: 'completed', work_id: 'work-1', work_title: '青禾图书馆', cards: [card],
    })
    vi.spyOn(guidesApi, 'verify').mockResolvedValue(verified)

    await view.get('form').trigger('submit')
    await flushPromises()
    expect(view.text()).toContain('2024 年开放。')
    expect(view.findAll('summary').find(summary => summary.text().includes('参考资料'))?.text()).toContain('1')

    const explanationSummary = view.findAll('summary').find(summary => summary.text().includes('深入解释'))
    expect(explanationSummary).toBeDefined()
    await explanationSummary!.trigger('click')
    const editButton = view.findAll('button').find(button => button.text() === '编辑解释')
    expect(editButton).toBeDefined()
    await editButton!.trigger('click')
    await view.get('textarea[aria-label="编辑导读解释"]').setValue('我已修改解释。')
    const saveButton = view.findAll('button').find(button => button.text() === '完成修改')
    await saveButton!.trigger('click')
    expect(view.text()).toContain('待复核')
    expect(view.get('.guide-status').text()).toBe('待复核')

    const recheckButton = view.findAll('button').find(button => button.text() === '重新核查')
    expect(recheckButton).toBeDefined()
    await recheckButton!.trigger('click')
    await flushPromises()
    expect(view.text()).toContain('有证据支持')
  })

  it('opens the corresponding article paragraph from a guide card', async () => {
    const view = await openGuide()
    vi.spyOn(guidesApi, 'generate').mockResolvedValue({
      status: 'completed', work_id: 'work-1', work_title: '青禾图书馆', cards: [card],
    })
    await view.get('form').trigger('submit')
    await flushPromises()
    await vi.waitFor(() => expect(view.findAll('button').some(button => button.text().includes('定位原文'))).toBe(true))
    const locateButton = view.findAll('button').find(button => button.text().includes('定位原文'))
    expect(locateButton).toBeDefined()
    await locateButton!.trigger('click')
    await flushPromises()
    expect(router?.currentRoute.value.name).toBe('creation')
    expect(router?.currentRoute.value.query).toEqual({ workId: 'work-1', paragraphIndex: '1' })
  })

  it('lets readers jump between questions and highlights the selected question', async () => {
    const view = await openGuide()
    vi.spyOn(guidesApi, 'generate').mockResolvedValue({
      status: 'completed', work_id: 'work-1', work_title: '青禾图书馆',
      cards: [card, { ...card, question: '文章还提到了什么？', paragraph_index: 0 }],
    })
    await view.get('form').trigger('submit')
    await flushPromises()
    await vi.waitFor(() => expect(view.findAll('.guide-question-link')).toHaveLength(2))
    const questions = view.findAll('.guide-question-link')
    expect(questions).toHaveLength(2)
    await questions[1].trigger('click')
    expect(questions[1].attributes('aria-current')).toBe('location')
  })

  it('restores a saved guide with review flags and updates the same project item', async () => {
    const view = await openGuide()
    const saved = { id: 'saved-guide', title: '保存的导读', content: '导读正文', kind: 'guide' as const, project_id: 'project', data: { work_id: 'work-1', cards: [card], needs_review: [true] }, created_at: '', updated_at: '' }
    vi.spyOn(worksApi, 'get').mockResolvedValue(saved)
    vi.spyOn(worksApi, 'projects').mockResolvedValue([{ id: 'project', title: '阅读项目', created_at: '' }])
    const update = vi.spyOn(worksApi, 'update').mockResolvedValue(saved)
    const generate = vi.spyOn(guidesApi, 'generate')
    await router!.push('/guide?savedWorkId=saved-guide')
    await flushPromises()
    expect(view.text()).toContain('待复核')
    expect(generate).not.toHaveBeenCalled()
    await view.findAll('button').find(button => button.text() === '保存修改')!.trigger('click')
    await flushPromises()
    await view.get('dialog form').trigger('submit')
    await flushPromises()
    expect(update).toHaveBeenCalledWith('saved-guide', saved.title, expect.any(String), expect.objectContaining({ kind: 'guide', project_id: 'project', data: saved.data }))
  })
})
