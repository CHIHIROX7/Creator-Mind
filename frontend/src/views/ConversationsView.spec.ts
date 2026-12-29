import { createPinia, setActivePinia } from 'pinia'
import { flushPromises, mount, type VueWrapper } from '@vue/test-utils'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import ConversationsView from './ConversationsView.vue'
import ChatAttachments from '@/components/ChatAttachments.vue'
import { useAuthStore } from '@/stores/auth'
import { useDraftsStore } from '@/stores/drafts'
import { conversationsApi } from '@/api/conversations'
import { api } from '@/api/client'

const push = vi.hoisted(() => vi.fn())
vi.mock('vue-router', () => ({ useRouter: () => ({ push }), useRoute: () => ({ query: {} }) }))
vi.mock('@/api/conversations', () => ({ conversationsApi: { list: vi.fn(), messages: vi.fn(), create: vi.fn(), rename: vi.fn(), remove: vi.fn(), send: vi.fn(), chat: vi.fn() } }))
const conversation = { id: 'one', title: '会话', created_at: '2026-01-01', updated_at: '2026-01-01' }

describe('conversation identity boundary', () => {
  let auth: ReturnType<typeof useAuthStore>
  let wrapper: VueWrapper | undefined
  beforeEach(() => {
    vi.clearAllMocks()
    vi.spyOn(api, 'listSources').mockResolvedValue([])
    vi.stubGlobal('BroadcastChannel', undefined)
    setActivePinia(createPinia())
    auth = useAuthStore()
    auth.user = { id: 'user-a', username: 'user_a' }
    auth.status = 'authenticated'
    vi.mocked(conversationsApi.list).mockResolvedValue([conversation])
    vi.mocked(conversationsApi.messages).mockResolvedValue([])
  })
  afterEach(() => { wrapper?.unmount(); auth.$dispose(); vi.unstubAllGlobals() })

  it('sends selected role and preferences and prepares role follow-up without sending', async () => {
    vi.mocked(conversationsApi.messages).mockResolvedValue([{ id: 'reply', conversation_id: 'one', role: 'assistant', content: '需要继续检查的正文', created_at: '2026-01-01', workflow_result: { agent_role: 'writer', activity: [{ tool: 'write_draft', status: 'completed' }] } }])
    vi.mocked(conversationsApi.chat).mockResolvedValue({ user_message: { id: 'user', conversation_id: 'one', role: 'user', content: '核查这段话', created_at: '2026-01-01' }, assistant_message: null, status: 'completed' })
    wrapper = mount(ConversationsView)
    await flushPromises()
    const follow = wrapper.findAll('button').find(button => button.text() === '请核查员检查')!
    await follow.trigger('click')
    expect(conversationsApi.chat).not.toHaveBeenCalled()
    expect(wrapper.get('textarea').element.value).toContain('需要继续检查的正文')
    expect(wrapper.text()).toContain('本轮协作记录')
    await wrapper.get('textarea').setValue('核查这段话')
    await wrapper.get('form').trigger('submit')
    await flushPromises()
    expect(conversationsApi.chat).toHaveBeenCalledWith('one', expect.objectContaining({ agent_role: 'verifier', agent_preferences: { audience: '普通读者', tone: 'natural', format: '科普文章' } }))
  })
  it('searches all available materials including ready attachments with web enabled', async () => {
    vi.mocked(conversationsApi.chat).mockResolvedValue({ user_message: { id: 'u', conversation_id: 'one', role: 'user', content: '概括附件', created_at: '2026-01-01' }, assistant_message: null, status: 'completed' })
    wrapper = mount(ConversationsView)
    await flushPromises()
    wrapper.findComponent(ChatAttachments).vm.$emit('change', [{ id: 'attached', status: 'ready', filename: 'notes.txt' }], false)
    await wrapper.get('textarea').setValue('概括附件')
    await wrapper.get('form').trigger('submit')
    await flushPromises()
    expect(conversationsApi.chat).toHaveBeenCalledWith('one', expect.objectContaining({ use_sources: true, source_ids: null, include_shared: true, use_web: true }))
  })
  it('snapshots unsent input before expiry and clears private data immediately', async () => {
    wrapper = mount(ConversationsView)
    await flushPromises()
    await wrapper.get('textarea').setValue('尚未发送')
    auth.invalidate()
    await flushPromises()
    expect(useDraftsStore().chats).toEqual([{ userId: 'user-a', conversationId: 'one', text: '尚未发送' }])
    expect(wrapper.find('textarea').exists()).toBe(false)
    expect(wrapper.text()).not.toContain('会话（1）')
  })
  it('restores text only after fresh list and message access verification', async () => {
    const drafts = useDraftsStore()
    drafts.saveChat('user-a', 'one', '恢复输入')
    let resolve!: (messages: []) => void
    vi.mocked(conversationsApi.messages).mockImplementation(() => new Promise<[]>((done) => { resolve = done }))
    wrapper = mount(ConversationsView)
    await flushPromises()
    expect((wrapper.get('textarea').element as HTMLTextAreaElement).value).toBe('')
    resolve([])
    await flushPromises()
    expect((wrapper.get('textarea').element as HTMLTextAreaElement).value).toBe('恢复输入')
    expect(wrapper.text()).toContain('已恢复')
  })
  it('preserves a suspended draft if identity expires again during resource validation', async () => {
    const drafts = useDraftsStore()
    drafts.saveChat('user-a', 'one', '尚未恢复的输入')
    let resolve!: (messages: []) => void
    vi.mocked(conversationsApi.messages).mockImplementation(() => new Promise<[]>((done) => { resolve = done }))
    wrapper = mount(ConversationsView)
    await flushPromises()
    auth.invalidate()
    resolve([])
    await flushPromises()
    expect(drafts.takeChat('user-a', 'one', true)).toBe('尚未恢复的输入')
    expect(wrapper.find('textarea').exists()).toBe(false)
  })
  it('drops a draft if the target is no longer accessible', async () => {
    const drafts = useDraftsStore()
    drafts.saveChat('user-a', 'deleted', 'private')
    wrapper = mount(ConversationsView)
    await flushPromises()
    expect(drafts.chats).toEqual([])
    expect((wrapper.get('textarea').element as HTMLTextAreaElement).value).toBe('')
  })
  it.each(['success', 'error'])('ignores late %s and finally after identity expiry', async (outcome) => {
    let resolve!: (value: typeof conversation) => void
    let reject!: (reason: Error) => void
    vi.mocked(conversationsApi.create).mockImplementation(() => new Promise((done, fail) => { resolve = done; reject = fail }))
    wrapper = mount(ConversationsView)
    await flushPromises()
    await wrapper.get('button[aria-label="新建对话"]').trigger('click')
    auth.invalidate()
    await flushPromises()
    if (outcome === 'success') resolve({ ...conversation, id: 'late', title: '迟到私有内容' })
    else reject(new Error('迟到错误'))
    await flushPromises()
    expect(wrapper.text()).not.toContain('迟到')
    expect(wrapper.find('textarea').exists()).toBe(false)
  })
  it('does not save expired drafts on a normal route unmount', async () => {
    wrapper = mount(ConversationsView)
    await flushPromises()
    await wrapper.get('textarea').setValue('normal route draft')
    wrapper.unmount(); wrapper = undefined
    expect(useDraftsStore().chats).toEqual([])
  })

  const reply = () => ({
    status: 'completed' as const,
    user_message: { id: 'user-message', conversation_id: 'one', role: 'user' as const, content: '帮我写文章', created_at: '2026-01-01' },
    assistant_message: { id: 'assistant-message', conversation_id: 'one', role: 'assistant' as const, content: '这是文章正文', created_at: '2026-01-01', workflow_result: { status: 'completed', intent: 'create_content', draft: '这是文章正文', intent_slots: { topic: '阅读' } } },
  })
  it('sends through real chat endpoint and transfers a draft into the editor', async () => {
    vi.mocked(conversationsApi.chat).mockResolvedValue(reply())
    wrapper = mount(ConversationsView)
    await flushPromises()
    await wrapper.get('textarea').setValue('帮我写文章')
    await wrapper.get('form').trigger('submit')
    await flushPromises()
    expect(conversationsApi.chat).toHaveBeenCalledWith('one', expect.objectContaining({ content: '帮我写文章', mode: 'auto', use_sources: true, use_web: true }))
    expect(conversationsApi.send).not.toHaveBeenCalled()
    expect(wrapper.text()).toContain('这是文章正文')
    await wrapper.findAll('button').find((button) => button.text() === '带到文章编辑器')!.trigger('click')
    expect(useDraftsStore().creation?.title).toBe('阅读')
    expect(JSON.stringify(useDraftsStore().creation?.content)).toContain('这是文章正文')
    expect(push).toHaveBeenCalledWith({ name: 'creation' })
  })
  it('reuses request id after an unknown delivery outcome', async () => {
    vi.mocked(conversationsApi.chat).mockRejectedValueOnce(new Error('网络中断')).mockResolvedValueOnce(reply())
    wrapper = mount(ConversationsView)
    await flushPromises()
    await wrapper.get('textarea').setValue('帮我写文章')
    await wrapper.get('form').trigger('submit')
    await flushPromises()
    expect((wrapper.get('textarea').element as HTMLTextAreaElement).value).toBe('帮我写文章')
    await wrapper.get('form').trigger('submit')
    await flushPromises()
    const calls = vi.mocked(conversationsApi.chat).mock.calls
    expect(calls[0][1].request_id).toBe(calls[1][1].request_id)
    expect(wrapper.text()).toContain('这是文章正文')
  })
  it('retries a persisted failed message and replaces it by id', async () => {
    const body = { request_id: 'retry', content: '帮我写文章', mode: 'chat' as const, use_sources: false, source_ids: null, search_mode: 'keyword' as const }
    vi.mocked(conversationsApi.messages).mockResolvedValue([{ ...reply().user_message, workflow_result: { status: 'failed', request: body, error_message: '暂时不可用' } }])
    vi.mocked(conversationsApi.chat).mockResolvedValue(reply())
    wrapper = mount(ConversationsView)
    await flushPromises()
    await wrapper.findAll('button').find((button) => button.text() === '重试这条消息')!.trigger('click')
    await flushPromises()
    expect(conversationsApi.chat).toHaveBeenCalledWith('one', body)
    expect(wrapper.text()).not.toContain('重试这条消息')
    expect(wrapper.text().match(/帮我写文章/g)).toHaveLength(1)
  })
  it('drops an assistant reply arriving after identity expiry', async () => {
    let resolve!: (value: ReturnType<typeof reply>) => void
    vi.mocked(conversationsApi.chat).mockImplementation(() => new Promise((done) => { resolve = done }))
    wrapper = mount(ConversationsView)
    await flushPromises()
    await wrapper.get('textarea').setValue('帮我写文章')
    await wrapper.get('form').trigger('submit')
    auth.invalidate()
    resolve(reply())
    await flushPromises()
    expect(wrapper.text()).not.toContain('这是文章正文')
    expect(wrapper.find('textarea').exists()).toBe(false)
  })
})
