import { createPinia, setActivePinia } from 'pinia'
import { flushPromises, mount } from '@vue/test-utils'
import { afterEach, beforeEach, expect, it, vi } from 'vitest'
import SettingsView from './SettingsView.vue'
import { useAuthStore } from '@/stores/auth'
let auth: ReturnType<typeof useAuthStore>
beforeEach(() => { vi.stubGlobal('BroadcastChannel', undefined); setActivePinia(createPinia()); auth = useAuthStore(); auth.user = { id: 'test', username: 'reader' }; auth.status = 'authenticated' })
afterEach(() => { auth.$dispose(); vi.restoreAllMocks(); vi.unstubAllGlobals() })
it('saves a nickname through the authenticated store', async () => {
  const save = vi.spyOn(auth, 'saveProfile').mockResolvedValue()
  const view = mount(SettingsView, { global: { stubs: ['PasswordForm', 'RouterLink'] } })
  await view.get('#profile-name').setValue('青禾')
  await view.get('.profile-form').trigger('submit')
  await flushPromises()
  expect(save).toHaveBeenCalledWith('青禾')
  expect(view.get('[role="status"]').text()).toContain('昵称已保存')
  view.unmount()
})
it('requires explicit confirmation before enabling account closure', async () => {
  const close = vi.spyOn(auth, 'closeAccount').mockResolvedValue()
  const view = mount(SettingsView, { global: { stubs: ['PasswordForm', 'RouterLink'] } })
  await view.get('.closure-trigger').trigger('click')
  expect(view.get('.closure-form button[type="submit"]').attributes('disabled')).toBeDefined()
  await view.get('#closure-password').setValue('test-password')
  await view.get('#closure-confirmation').setValue('注销账号')
  expect(view.get('.closure-form button[type="submit"]').attributes('disabled')).toBeUndefined()
  await view.get('.closure-form').trigger('submit')
  await flushPromises()
  expect(close).toHaveBeenCalledWith('test-password', '注销账号')
  expect((view.get('#closure-password').element as HTMLInputElement).value).toBe('')
  view.unmount()
})
