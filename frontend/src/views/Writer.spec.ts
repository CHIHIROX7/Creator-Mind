import { createPinia, setActivePinia } from 'pinia'
import { flushPromises, mount } from '@vue/test-utils'
import { routeLocationKey } from 'vue-router'
import { expect, it, vi } from 'vitest'
import { ApiError, request } from '@/api/client'
import { useAuthStore } from '@/stores/auth'
import CreationView from './CreationView.vue'

vi.mock('@/api/client', async importOriginal => ({
  ...await importOriginal<typeof import('@/api/client')>(), request: vi.fn(), api: { listSources: vi.fn().mockResolvedValue([]) },
}))

function mountCreation() {
  return mount(CreationView, {
    global: { provide: { [routeLocationKey]: { query: {} } } },
  })
}

it.each(['模型密钥无效，请检查后端配置。', '模型账户余额不足。'])(
  'inserts plain text safely and preserves it on a later error (%s)', async (message) => {
    vi.spyOn(window, 'confirm').mockReturnValue(true)
    setActivePinia(createPinia())
    const auth = useAuthStore()
    auth.user = { id: 'user-a', username: 'user_a' }
    auth.status = 'authenticated'
    vi.mocked(request).mockResolvedValue({ status: 'completed', current_step: 'verification',
      draft: '<b>科普正文</b>', sources: [], verification: {
        status: 'not_verified', verification_notes: [],
      } })
    const view = mountCreation()
    try {
      await flushPromises()
      await view.get('#article-title').setValue('天文')
      await view.get('form').trigger('submit')
      await flushPromises()
      expect(request).toHaveBeenCalledWith('/workflow/create', expect.objectContaining({
        method: 'POST', body: expect.stringContaining('"topic":"天文"'),
      }), { private: true })
      expect(view.get('.ProseMirror').text()).toBe('<b>科普正文</b>')
      vi.mocked(request).mockRejectedValueOnce(new ApiError(message, 502))
      await view.get('form').trigger('submit')
      await flushPromises()
      expect(view.get('[role="alert"]').text()).toContain('写作服务暂时不可用')
      expect(view.get('.ProseMirror').text()).toBe('<b>科普正文</b>')
      expect(view.get('form button').attributes('disabled')).toBeUndefined()
    } finally {
      view.unmount()
      auth.$dispose()
    }
  },
)
