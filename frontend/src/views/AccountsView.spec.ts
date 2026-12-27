import { flushPromises, mount } from '@vue/test-utils'
import { expect, it, vi } from 'vitest'
import { request } from '@/api/client'
import AccountsView from './AccountsView.vue'
import CreationJobs from '@/components/CreationJobs.vue'

vi.mock('@/api/client', () => ({ request: vi.fn() }))

it('registers a standard account and displays duplicate names', async () => {
  vi.mocked(request).mockRejectedValueOnce(new Error('用户名已被使用')).mockResolvedValueOnce({ username: 'user2' })
  const view = mount(AccountsView, { global: { stubs: { RouterLink: true } } })
  await view.get('input').setValue('user1')
  await view.get('input[type=password]').setValue('a-test-password-1234')
  await view.get('form').trigger('submit')
  await flushPromises()
  expect(view.text()).toContain('用户名已被使用')
  await view.get('input').setValue('user2')
  await view.get('form').trigger('submit')
  await flushPromises()
  expect(request).toHaveBeenLastCalledWith('/auth/register',
    { method: 'POST', body: JSON.stringify({ username: 'user2', password: 'a-test-password-1234' }) },
    { private: false, scoped: true, csrf: true })
  expect(view.text()).toContain('账号已创建')
})

it('restores tasks, retries a failed attempt and imports by ID', async () => {
  const job = { id: 'abc', topic: '青禾', attempt: 1, status: 'failed', error_message: '写作失败' }
  vi.mocked(request).mockResolvedValueOnce([job]).mockResolvedValueOnce({})
    .mockResolvedValueOnce([{ ...job, status: 'completed', error_message: null, has_draft: true }])
  const controller = new AbortController()
  const view = mount(CreationJobs, { props: { signal: controller.signal } })
  await view.get('button').trigger('click')
  await flushPromises()
  expect(view.text()).toContain('写作失败')
  const confirm = vi.spyOn(window, 'confirm').mockReturnValue(true)
  await view.get('article button').trigger('click')
  await flushPromises()
  expect(request).toHaveBeenCalledWith('/workflow/jobs/abc/retry?attempt=1',
    expect.objectContaining({ method: 'POST' }), { private: true })
  await view.get('article button').trigger('click')
  expect(view.emitted('select')).toEqual([['abc']])
  controller.abort()
  await flushPromises()
  expect(view.text()).not.toContain('青禾')
  confirm.mockRestore()
})

it('cancels the displayed queued attempt', async () => {
  const job = { id: 'xyz', topic: '阅读', attempt: 2, status: 'queued' }
  vi.mocked(request).mockResolvedValueOnce([job]).mockResolvedValueOnce({})
    .mockResolvedValueOnce([{ ...job, status: 'cancelled' }])
  const view = mount(CreationJobs, { props: { signal: new AbortController().signal } })
  const confirm = vi.spyOn(window, 'confirm').mockReturnValue(true)
  try {
    await view.get('button').trigger('click')
    await flushPromises()
    expect(view.get('article button').text()).toBe('取消排队')
    await view.get('article button').trigger('click')
    await flushPromises()
    expect(request).toHaveBeenCalledWith('/workflow/jobs/xyz/cancel?attempt=2',
      expect.objectContaining({ method: 'POST' }), { private: true })
    expect(view.get('article').text()).toContain('已取消')
    expect(view.find('article button').exists()).toBe(false)
  } finally {
    view.unmount()
    confirm.mockRestore()
  }
})
