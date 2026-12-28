import { createPinia, setActivePinia } from 'pinia'
import { defineComponent, nextTick, ref } from 'vue'
import { mount, type VueWrapper } from '@vue/test-utils'
import { afterEach, beforeEach, expect, it, vi } from 'vitest'
import { useAuthStore } from '@/stores/auth'
import { useLocalRecovery } from './useLocalRecovery'

let view: VueWrapper | undefined
beforeEach(() => { vi.useFakeTimers(); vi.stubGlobal('BroadcastChannel', undefined); localStorage.clear(); setActivePinia(createPinia()) })
afterEach(() => { view?.unmount(); vi.useRealTimers(); vi.restoreAllMocks(); vi.unstubAllGlobals() })
function open(userId = 'owner') {
  const auth = useAuthStore()
  auth.user = { id: userId, username: userId }; auth.status = 'authenticated'
  const text = ref('原正文')
  let draft!: ReturnType<typeof useLocalRecovery<{ text: string }>>
  view = mount(defineComponent({ setup() { draft = useLocalRecovery('article:w', () => text.value ? ({ text: text.value }) : null, value => { text.value = value.text }, () => true); return () => null } }))
  return { text, draft, auth }
}
it('debounces edits, recovers after reopening and keeps the saved original until confirmed', async () => {
  const first = open()
  first.text.value = '未完成的修改'
  await nextTick(); vi.advanceTimersByTime(950)
  expect(first.draft.state.value).toContain('已自动保存')
  view!.unmount()
  const second = open()
  expect(second.draft.hasRecovery.value).toBe(true)
  expect(second.text.value).toBe('原正文')
  await second.draft.recover()
  expect(second.text.value).toBe('未完成的修改')
})
it('never restores another user’s draft or writes after identity reset', async () => {
  const first = open()
  first.text.value = '私有草稿'; await nextTick(); vi.advanceTimersByTime(950)
  view!.unmount()
  const other = open('other')
  expect(other.draft.hasRecovery.value).toBe(false)
  other.auth.invalidate()
  other.text.value = '迟到的内容'; await nextTick(); vi.advanceTimersByTime(950)
  expect(localStorage.getItem('creatormind:draft:v1:other:article:w')).toBeNull()
})
it('does not recreate a discarded draft on unmount and reports quota failures', async () => {
  const { text, draft } = open()
  text.value = '修改'; await nextTick(); vi.advanceTimersByTime(950)
  draft.discard(); view!.unmount()
  expect(localStorage.getItem('creatormind:draft:v1:owner:article:w')).toBeNull()
  const next = open()
  vi.spyOn(Storage.prototype, 'setItem').mockImplementation(() => { throw new Error('quota') })
  next.text.value = '更多修改'; await nextTick(); vi.advanceTimersByTime(950)
  expect(next.draft.state.value).toContain('自动保存失败')
})
it('removes the old browser draft when the editor is deliberately cleared', async () => {
  const { text } = open()
  text.value = '待删除正文'; await nextTick(); vi.advanceTimersByTime(950)
  expect(localStorage.getItem('creatormind:draft:v1:owner:article:w')).not.toBeNull()
  text.value = ''; await nextTick(); vi.advanceTimersByTime(950)
  expect(localStorage.getItem('creatormind:draft:v1:owner:article:w')).toBeNull()
})
