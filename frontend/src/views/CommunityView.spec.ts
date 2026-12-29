import { createPinia, setActivePinia } from 'pinia'
import { flushPromises, mount, type VueWrapper } from '@vue/test-utils'
import { createMemoryHistory, createRouter } from 'vue-router'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { useAuthStore } from '@/stores/auth'
import CommunityView from './CommunityView.vue'

const mocks = vi.hoisted(() => ({ request: vi.fn(), listSources: vi.fn(), listWorks: vi.fn() }))

vi.mock('@/api/client', async (importOriginal) => {
  const actual = await importOriginal<typeof import('@/api/client')>()
  return { ...actual, api: { ...actual.api, listSources: mocks.listSources }, request: mocks.request }
})
vi.mock('@/api/works', async (importOriginal) => {
  const actual = await importOriginal<typeof import('@/api/works')>()
  return { ...actual, worksApi: { ...actual.worksApi, list: mocks.listWorks } }
})

const material = {
  id: 'post-1', kind: 'material', work_kind: null, title: '数字馆藏与历史时间线整理',
  description: '资料说明', content: '完整素材正文\n第二段内容也应显示。', data: null,
  author_id: 'other-user', author_name: '创作者', allow_download: true,
  source_filename: 'history.txt', source_content_type: 'text/plain', source_url: 'https://example.org/history',
  like_count: 0, comment_count: 0, liked: false, favorited: false, created_at: '2026-12-29T01:00:00Z',
}
const work = {
  id: 'work-1', title: '我的作品', content: '作品正文', kind: 'article' as const, data: null,
  created_at: '2026-12-29T01:00:00Z', updated_at: '2026-12-29T01:00:00Z',
}
const contact = {
  user_id: 'other-user', username: 'creator', display_name: '创作者',
  last_message: '之前的消息', created_at: '2026-12-29T01:00:00Z', unread: 0,
}

describe('community plaza', () => {
  let wrapper: VueWrapper
  let auth: ReturnType<typeof useAuthStore>
  let router: ReturnType<typeof createRouter>
  let showModal: ReturnType<typeof vi.fn>
  let closeModal: ReturnType<typeof vi.fn>
  let originalShowModal: PropertyDescriptor | undefined
  let originalCloseModal: PropertyDescriptor | undefined

  beforeEach(async () => {
    vi.stubGlobal('BroadcastChannel', undefined)
    originalShowModal = Object.getOwnPropertyDescriptor(HTMLDialogElement.prototype, 'showModal')
    originalCloseModal = Object.getOwnPropertyDescriptor(HTMLDialogElement.prototype, 'close')
    showModal = vi.fn(function (this: HTMLDialogElement) { this.setAttribute('open', '') })
    closeModal = vi.fn(function (this: HTMLDialogElement) {
      this.removeAttribute('open')
      this.dispatchEvent(new Event('close'))
    })
    Object.defineProperty(HTMLDialogElement.prototype, 'showModal', { configurable: true, value: showModal })
    Object.defineProperty(HTMLDialogElement.prototype, 'close', { configurable: true, value: closeModal })

    const pinia = createPinia()
    setActivePinia(pinia)
    auth = useAuthStore()
    auth.user = { id: 'user-1', username: 'luos' }
    auth.status = 'authenticated'
    router = createRouter({ history: createMemoryHistory(), routes: [{ path: '/community', component: CommunityView }] })
    await router.push('/community')

    mocks.request.mockReset().mockImplementation(async (path: string) => {
      if (path.startsWith('/community/posts?')) return { items: [structuredClone(material)], total: 1 }
      if (path === '/community/messages') return []
      if (path === '/community/posts/post-1/comments') return []
      return undefined
    })
    mocks.listSources.mockReset().mockResolvedValue([])
    mocks.listWorks.mockReset().mockResolvedValue([work])
    wrapper = mount(CommunityView, { global: { plugins: [pinia, router] } })
    await flushPromises()
  })

  afterEach(() => {
    wrapper?.unmount()
    auth?.$dispose()
    if (originalShowModal) Object.defineProperty(HTMLDialogElement.prototype, 'showModal', originalShowModal)
    else Reflect.deleteProperty(HTMLDialogElement.prototype, 'showModal')
    if (originalCloseModal) Object.defineProperty(HTMLDialogElement.prototype, 'close', originalCloseModal)
    else Reflect.deleteProperty(HTMLDialogElement.prototype, 'close')
    vi.restoreAllMocks()
    vi.unstubAllGlobals()
  })

  it('shows the complete shared material and its source link', () => {
    expect(wrapper.get('.community-material-content').text()).toContain('完整素材正文\n第二段内容也应显示。')
    expect(wrapper.get('.community-material-meta a').attributes('href')).toBe('https://example.org/history')
    expect(wrapper.get('.community-access').text()).toBe('开放下载与加入')
  })

  it('hides download and import controls on the publisher own posts', async () => {
    auth.user = { id: material.author_id, username: 'publisher' }
    await flushPromises()
    const actions = wrapper.get('.community-actions').text()
    expect(actions).not.toContain('下载')
    expect(actions).not.toContain('添加到我的')
    expect(actions).toContain('撤下')
  })

  it('does not show the previous feed as favorites when loading fails', async () => {
    mocks.request.mockRejectedValue(new Error('数据服务暂时不可用'))
    const saved = wrapper.findAll('.community-tabs button').find(button => button.text() === '我的收藏')!
    await saved.trigger('click')
    await flushPromises()
    expect(wrapper.findAll('.community-card')).toHaveLength(0)
    expect(wrapper.get('[role="alert"]').text()).toContain('数据服务暂时不可用')
  })

  it('opens publishing in the modal layer and sends the selected work settings', async () => {
    await wrapper.get('.community-heading-actions button').trigger('click')
    await flushPromises()

    const dialog = wrapper.get<HTMLDialogElement>('.community-dialog')
    expect(showModal).toHaveBeenCalledOnce()
    expect(dialog.element.open).toBe(true)
    await wrapper.get('input[placeholder="给分享内容起个标题"]').setValue('分享标题')
    await wrapper.get('textarea[placeholder="介绍创作背景、使用方式或想交流的问题"]').setValue('分享说明')
    await wrapper.get('.community-permission input').setValue(true)
    await wrapper.get('.community-dialog form').trigger('submit')
    await flushPromises()

    const publishCall = mocks.request.mock.calls.find(([path, init]) => path === '/community/posts' && init?.method === 'POST')
    expect(publishCall?.[1]?.body).toContain('"work_id":"work-1"')
    expect(publishCall?.[1]?.body).toContain('"allow_download":true')
    expect(dialog.element.open).toBe(false)
  })

  it('offers only indexed materials for publishing', async () => {
    mocks.listSources.mockResolvedValue([
      { id: 'source-pending', title: '索引中', filename: 'pending.txt', status: 'processing' },
      { id: 'source-ready', title: '已就绪', filename: 'ready.txt', status: 'ready' },
    ])
    await wrapper.get('.community-heading-actions button').trigger('click')
    await flushPromises()
    await wrapper.findAll('.community-dialog select')[0].setValue('material')
    await flushPromises()

    const assetSelect = wrapper.findAll('.community-dialog select')[1]
    expect(assetSelect.findAll('option').map(option => option.attributes('value'))).toEqual(['source-ready'])
  })

  it('filters posts, updates likes and submits a comment', async () => {
    const materialTab = wrapper.findAll('.community-tabs button').find(button => button.text() === '素材')!
    await materialTab.trigger('click')
    await flushPromises()
    expect(mocks.request.mock.calls.some(([path]) => path.includes('kind=material'))).toBe(true)

    const likeButton = wrapper.findAll('.community-actions button').find(button => button.text().startsWith('点赞'))!
    await likeButton.trigger('click')
    await flushPromises()
    expect(mocks.request.mock.calls.some(([path]) => path === '/community/posts/post-1/like')).toBe(true)
    expect(wrapper.findAll('.community-actions button').some(button => button.text() === '已点赞 · 1')).toBe(true)

    const commentButton = wrapper.findAll('.community-actions button').find(button => button.text().startsWith('评论'))
    await commentButton!.trigger('click')
    await flushPromises()
    await wrapper.get('.community-comment-form input').setValue('补充说明')
    await wrapper.get('.community-comment-form').trigger('submit')
    await flushPromises()
    expect(mocks.request.mock.calls.some(([path, init]) => path === '/community/posts/post-1/comments' && init?.method === 'POST')).toBe(true)
  })

  it('opens a conversation and sends a direct message', async () => {
    mocks.request.mockImplementation(async (path: string, init?: RequestInit) => {
      if (path.startsWith('/community/posts?')) return { items: [structuredClone(material)], total: 1 }
      if (path === '/community/messages') return [contact]
      if (path === '/community/messages/other-user' && init?.method === 'POST') return { id: 'message-2' }
      if (path === '/community/messages/other-user') return [{ id: 'message-1', sender_id: 'other-user', recipient_id: 'user-1', content: '之前的消息', created_at: '2026-12-29T01:00:00Z' }]
      return undefined
    })

    await wrapper.get('.community-tabs button:last-child').trigger('click')
    await flushPromises()
    await wrapper.get('.community-contact').trigger('click')
    await flushPromises()
    await wrapper.get('.community-chat-composer textarea').setValue('你好')
    await wrapper.get('.community-chat-composer').trigger('submit')
    await flushPromises()

    expect(mocks.request.mock.calls.some(([path, init]) => path === '/community/messages/other-user' && init?.method === 'POST')).toBe(true)
  })
})
