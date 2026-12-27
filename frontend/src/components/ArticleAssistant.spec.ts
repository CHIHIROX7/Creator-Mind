import { createPinia, setActivePinia } from 'pinia'
import { flushPromises, mount, type VueWrapper } from '@vue/test-utils'
import { Editor } from '@tiptap/vue-3'
import StarterKit from '@tiptap/starter-kit'
import { afterEach, beforeEach, expect, it, vi } from 'vitest'
import { request } from '@/api/client'
import { useAuthStore } from '@/stores/auth'
import ArticleAssistant from './ArticleAssistant.vue'

vi.mock('@/api/client', async importOriginal => ({ ...await importOriginal<typeof import('@/api/client')>(), request: vi.fn() }))
let editor: Editor
let view: VueWrapper
beforeEach(() => {
  vi.clearAllMocks()
  setActivePinia(createPinia())
  const auth = useAuthStore()
  auth.user = { id: 'u', username: 'user' }; auth.status = 'authenticated'
  editor = new Editor({ extensions: [StarterKit], content: '<p>阅读有助于学习。</p>' })
  view = mount(ArticleAssistant, { props: { editor, generating: false } })
})
afterEach(() => { view.unmount(); editor.destroy(); useAuthStore().$dispose() })

it('generates publishing text without changing the article', async () => {
  vi.mocked(request).mockResolvedValue({ action: 'publish', titles: ['阅读的价值'], summary: '摘要', social_post: '发布文案' })
  await view.get('button').trigger('click'); await flushPromises()
  expect(view.text()).toContain('发布文案')
  await view.findAll('button').find(b => b.text().includes('使用标题'))!.trigger('click')
  expect(view.emitted('title')?.[0]).toEqual(['阅读的价值'])
  expect(editor.getText()).toBe('阅读有助于学习。')
})

it('previews and applies only the selected text', async () => {
  editor.commands.setTextSelection({ from: 1, to: 3 })
  await view.get('[aria-label="文章工具"]').setValue('revise')
  vi.mocked(request).mockResolvedValue({ action: 'revise', revised: '读书' })
  await view.get('button').trigger('click'); await flushPromises()
  expect(editor.getText()).toBe('阅读有助于学习。')
  await view.findAll('button').find(b => b.text() === '替换选中文段')!.trigger('click')
  expect(editor.getText()).toBe('读书有助于学习。')
})

it('drops a model result if the article changed while waiting', async () => {
  let finish!: (value: unknown) => void
  vi.mocked(request).mockImplementation(() => new Promise(resolve => { finish = resolve }))
  await view.get('button').trigger('click')
  editor.commands.insertContent('新增内容')
  finish({ action: 'publish', titles: ['旧标题'], summary: '旧摘要', social_post: '旧文案' })
  await flushPromises()
  expect(view.text()).toContain('正文已发生变化')
  expect(view.text()).not.toContain('旧标题')
})

it('offers interactive quiz answers with explanations', async () => {
  await view.get('[aria-label="文章工具"]').setValue('study')
  vi.mocked(request).mockResolvedValue({ action: 'study', cards: [{ title: '阅读', content: '帮助学习' }], questions: [{ question: '阅读的作用？', options: ['帮助学习', '选项二', '选项三', '选项四'], answer_index: 0, explanation: '正文介绍了阅读。' }] })
  await view.get('button').trigger('click'); await flushPromises()
  await view.findAll('button').find(b => b.text().startsWith('A.'))!.trigger('click')
  expect(view.text()).toContain('回答正确')
  expect(view.text()).toContain('正文介绍了阅读')
})
