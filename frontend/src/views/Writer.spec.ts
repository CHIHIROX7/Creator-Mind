import { createPinia, setActivePinia } from 'pinia'
import { flushPromises, mount } from '@vue/test-utils'
import { expect, it, vi } from 'vitest'
import { ApiError, request } from '@/api/client'
import { useAuthStore } from '@/stores/auth'
import CreationView from './CreationView.vue'

vi.mock('@/api/client', async importOriginal => ({
  ...await importOriginal<typeof import('@/api/client')>(), request: vi.fn(),
}))

it.each(['模型密钥无效，请检查后端配置。', '模型账户余额不足。'])(
  'previews text safely and preserves it on a later error (%s)', async (message) => {
    setActivePinia(createPinia())
    const auth = useAuthStore()
    auth.user = { id: 'user-a', username: 'user_a' }
    auth.status = 'authenticated'
    vi.mocked(request).mockResolvedValue({ draft: '<b>科普正文</b>', sources: [] })
    const view = mount(CreationView)
    try {
      await flushPromises()
      await view.get('#article-title').setValue('天文')
      await view.get('form').trigger('submit')
      await flushPromises()
      expect(request).toHaveBeenCalledWith('/writer/draft', expect.objectContaining({
        method: 'POST', body: expect.stringContaining('"topic":"天文"'),
      }), { private: true })
      expect(view.get('.ProseMirror').text()).toBe('')
      await view.findAll('button').find(b => b.text().includes('采用'))!.trigger('click')
      expect(view.get('.ProseMirror').text()).toBe('<b>科普正文</b>')
      vi.mocked(request).mockRejectedValueOnce(new ApiError(message, 502))
      await view.get('form').trigger('submit')
      await flushPromises()
      expect(view.get('[role="alert"]').text()).toContain(message)
      expect(view.get('.ProseMirror').text()).toBe('<b>科普正文</b>')
      expect(view.get('form button').attributes('disabled')).toBeUndefined()
    } finally {
      view.unmount()
      auth.$dispose()
    }
  },
)
