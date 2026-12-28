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
      { path: '/library', name: 'library', component: { template: '<div />' } },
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

  it('explains missing evidence and retries one card with the current keywords and scope', async () => {
    const view = await openGuide()
    const noEvidence = { ...card, evidence: [], retrieved_count: 0, verification: { status: 'not_verified' as const, verification_notes: [] } }
    vi.spyOn(guidesApi, 'generate').mockResolvedValue({ status: 'completed', work_id: 'work-1', work_title: '文章', cards: [noEvidence] })
    const retry = vi.spyOn(guidesApi, 'retryCard').mockResolvedValue(card)
    await view.get('form').trigger('submit')
    await flushPromises()
    expect(view.text()).toContain('根据文章解释')
    expect(view.text()).toContain('素材库未检索到匹配片段')
    await view.get('input[aria-label="导读检索关键词"]').setValue('开放时间')
    const button = view.findAll('button').find(b => b.text() === '重新检索并核查本卡')!
    await button.trigger('click')
    await flushPromises()
    expect(retry).toHaveBeenCalledWith(expect.objectContaining({ work_id: 'work-1', search_query: '开放时间', source_ids: null }))
    expect(view.text()).toContain('有证据支持')
  })

  it('sends web scope and shows external search links and snippet provenance', async () => {
    const view = await openGuide()
    const generate = vi.spyOn(guidesApi, 'generate').mockResolvedValue({
      status: 'completed', work_id: 'work-1', work_title: '联网导读', cards: [{ ...card, evidence: [], research_scope: 'web', web_checks: [{ claim: '图书馆于2020年开放', scope: 'article', verdict: 'contradicted', reason: '资料明确写2024年', evidence_id: 'W1', quote: '2024年开放', correction: '应为2024年' }], web_evidence: [{ evidence_id: 'W1', title: '阅读推广网页', url: 'https://example.com/report', excerpt: '网页摘要', retrieved_at: '2026-12-01T00:00:00Z', cited: true, content_type: 'search_snippet' }], verification: { status: 'not_verified', verification_notes: [] } }],
    })
    await view.get('select[aria-label="导读检索来源"]').setValue('web')
    await view.get('form').trigger('submit')
    await flushPromises()
    expect(generate).toHaveBeenCalledWith(expect.objectContaining({ retrieval_scope: 'web' }))
    expect(view.get('a[href="https://example.com/report"]').text()).toContain('阅读推广网页')
    expect(view.text()).toContain('网页搜索摘要')
    expect(view.text()).toContain('已被回答引用')
    expect(view.text()).toContain('与资料矛盾（可能有误）')
    expect(view.text()).toContain('建议更正：应为2024年')
  })

  it('keeps uncited search references visible without marking the card unsupported', async () => {
    const view = await openGuide()
    const excerpt = '电话的使用促进了日常问候语的传播。这是检索结果中的补充内容。'
    vi.spyOn(guidesApi, 'generate').mockResolvedValue({
      status: 'completed', work_id: 'work-1', work_title: '参考导读', cards: [{
        ...card, evidence: [], verification: { status: 'not_verified', verification_notes: [] },
        web_checks: [{ claim: '相关概括', scope: 'answer', verdict: 'insufficient', reason: '未直接匹配', evidence_id: null, quote: '', correction: '' }],
        web_evidence: [{ evidence_id: 'W1', title: '问候语研究', url: 'https://example.com/reference', excerpt, retrieved_at: '2026-12-01T00:00:00Z', cited: false, content_type: 'search_snippet' }],
      }],
    })
    await view.get('form').trigger('submit')
    await flushPromises()
    expect(view.get('.guide-status').text()).toBe('相关资料供参考')
    expect(view.get('.guide-summary').text()).toContain('1张附参考资料0项需要留意')
    expect(view.text()).toContain('简短大意：电话的使用促进了日常问候语的传播。')
    expect(view.text()).toContain(excerpt)
    expect(view.get('[aria-label="联网逐条核查"]').attributes('open')).toBeUndefined()
    expect(view.get('a[href="https://example.com/reference"]').text()).toContain('问候语研究')
  })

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
