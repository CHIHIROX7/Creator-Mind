import { flushPromises, mount } from '@vue/test-utils'
import { afterEach, expect, it, vi } from 'vitest'
import ChatAttachments from './ChatAttachments.vue'
import { api, request, type Source } from '@/api/client'
vi.mock('@/api/client', () => ({ api: { uploadSource: vi.fn() }, request: vi.fn() }))
afterEach(() => { vi.clearAllMocks(); vi.useRealTimers() })
const source = { id: 'source-1', filename: 'notes.txt', title: 'notes', status: 'ready', kind: 'fact' } as Source
async function select(wrapper: ReturnType<typeof mount>, file: File) {
  const input = wrapper.get('input')
  Object.defineProperty(input.element, 'files', { configurable: true, value: [file] })
  await input.trigger('change')
  await flushPromises()
}
it('uploads a file and emits its ready source, removing detaches without deletion', async () => {
  vi.mocked(api.uploadSource).mockResolvedValue(source)
  const wrapper = mount(ChatAttachments, { props: { disabled: false } })
  await select(wrapper, new File(['notes'], 'notes.txt'))
  expect(api.uploadSource).toHaveBeenCalledOnce()
  expect(wrapper.emitted('change')?.at(-1)).toEqual([[source], false])
  await wrapper.get('[aria-label="移除附件 notes.txt"]').trigger('click')
  expect(wrapper.emitted('change')?.at(-1)).toEqual([[], false])
  wrapper.unmount()
})
it('blocks sending until the processing source becomes ready', async () => {
  vi.useFakeTimers()
  vi.mocked(api.uploadSource).mockResolvedValue({ ...source, status: 'pending' })
  vi.mocked(request).mockResolvedValueOnce({ ...source, status: 'processing' }).mockResolvedValue(source)
  const wrapper = mount(ChatAttachments, { props: { disabled: false } })
  await select(wrapper, new File(['notes'], 'notes.txt'))
  expect(wrapper.emitted('change')?.at(-1)).toEqual([[], true])
  await vi.advanceTimersByTimeAsync(2500)
  expect(wrapper.emitted('change')?.at(-1)).toEqual([[source], false])
  wrapper.unmount()
  expect(vi.getTimerCount()).toBe(0)
})
it('rejects unsupported files without uploading', async () => {
  const wrapper = mount(ChatAttachments, { props: { disabled: false } })
  await select(wrapper, new File(['x'], 'file.exe'))
  expect(api.uploadSource).not.toHaveBeenCalled()
  expect(wrapper.get('[role="alert"]').text()).toContain('支持 PDF')
  wrapper.unmount()
})
