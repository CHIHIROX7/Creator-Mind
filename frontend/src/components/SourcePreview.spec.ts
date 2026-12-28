import { Blob as NodeBlob } from 'node:buffer'
import { createPinia, setActivePinia } from 'pinia'
import { flushPromises, mount } from '@vue/test-utils'
import { afterEach, beforeEach, expect, it, vi } from 'vitest'
import { api, type Source } from '@/api/client'
import { useAuthStore } from '@/stores/auth'
import SourcePreview from './SourcePreview.vue'

vi.mock('@/api/client', async importOriginal => ({ ...await importOriginal<typeof import('@/api/client')>(), api: { readSource: vi.fn() } }))
const source = { id: 's1', title: '笔记', filename: 'notes.md', content_type: 'text/markdown' } as Source
beforeEach(() => {
  setActivePinia(createPinia())
  const auth = useAuthStore()
  auth.user = { id: 'u1', username: 'user' }; auth.status = 'authenticated'
  Object.defineProperty(HTMLDialogElement.prototype, 'showModal', { configurable: true, value: vi.fn(function (this: HTMLDialogElement) { this.setAttribute('open', '') }) })
  URL.createObjectURL = vi.fn().mockReturnValue('blob:preview')
  URL.revokeObjectURL = vi.fn()
})
afterEach(() => { Reflect.deleteProperty(HTMLDialogElement.prototype, 'showModal'); vi.restoreAllMocks(); useAuthStore().$dispose() })

it('shows full Markdown as inert text and releases the file URL', async () => {
  vi.mocked(api.readSource).mockResolvedValue(new NodeBlob(['# 正文\n<script>alert(1)</script>']) as unknown as Blob)
  const view = mount(SourcePreview, { props: { source } })
  await flushPromises()
  expect(view.get('pre').text()).toContain('<script>alert(1)</script>')
  expect(view.find('script').exists()).toBe(false)
  expect(view.get('button').attributes('disabled')).toBeUndefined()
  view.unmount()
  expect(URL.revokeObjectURL).toHaveBeenCalledWith('blob:preview')
})

it('clears content and closes on authentication reset', async () => {
  vi.mocked(api.readSource).mockResolvedValue(new NodeBlob(['private content']) as unknown as Blob)
  const view = mount(SourcePreview, { props: { source } })
  await flushPromises()
  useAuthStore().invalidate()
  await flushPromises()
  expect(view.text()).not.toContain('private content')
  expect(view.emitted('close')).toHaveLength(1)
  view.unmount()
})

it('offers retry when reading the file fails', async () => {
  vi.mocked(api.readSource).mockRejectedValue(new Error('素材不存在'))
  const view = mount(SourcePreview, { props: { source } })
  await flushPromises()
  expect(view.get('[role="alert"]').text()).toContain('素材不存在')
  vi.mocked(api.readSource).mockResolvedValue(new NodeBlob(['retry works']) as unknown as Blob)
  await view.findAll('button').find(button => button.text() === '重新读取')!.trigger('click')
  await flushPromises()
  expect(view.get('pre').text()).toBe('retry works')
  view.unmount()
})

it('paginates without losing Unicode content and supports continuous reading', async () => {
  const content = '甲😀'.repeat(900)
  vi.mocked(api.readSource).mockResolvedValue(new NodeBlob([content]) as unknown as Blob)
  const view = mount(SourcePreview, { props: { source } })
  await flushPromises()
  const first = view.get('pre').element.textContent
  const next = view.findAll('button').find(button => button.text() === '下一页')!
  expect(view.text()).toContain('非原文页码')
  await next.trigger('click')
  const second = view.get('pre').element.textContent
  expect(first! + second!).toBe(content)
  expect(next.attributes('disabled')).toBeDefined()
  await view.findAll('button').find(button => button.text() === '连续阅读')!.trigger('click')
  expect(view.get('pre').element.textContent).toBe(content)
  view.unmount()
})
