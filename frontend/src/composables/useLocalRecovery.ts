import { computed, onBeforeUnmount, ref, shallowRef, watch } from 'vue'
import { useAuthStore } from '@/stores/auth'

// Drafts remain on this browser and are read only after the same identity is confirmed.
export function useLocalRecovery<T>(key: string, read: () => T | null, restore: (value: T) => Promise<void> | void, ready: () => boolean) {
  const auth = useAuthStore()
  const owner = auth.user?.id
  const storageKey = `creatormind:draft:v1:${owner}:${key}`
  const candidate = shallowRef<{ value: T; at: string }>()
  const state = ref('等待编辑')
  const savedAt = ref('')
  let timer: ReturnType<typeof setTimeout> | undefined
  let previous = ''
  let blocked = false
  let initialized = false
  const allowed = () => !blocked && auth.authenticated && auth.user?.id === owner
  try {
    const raw = localStorage.getItem(storageKey)
    if (raw && allowed()) {
      const parsed = JSON.parse(raw)
      if (parsed.version === 1 && parsed.value && typeof parsed.at === 'string') candidate.value = parsed
    }
  } catch { state.value = '本地草稿不可用，请保存到作品' }
  function flush() {
    clearTimeout(timer)
    if (!allowed() || !ready() || candidate.value) return
    const value = read()
    if (JSON.stringify(value) === previous) return
    try {
      if (value === null) {
        localStorage.removeItem(storageKey)
        previous = 'null'
        state.value = '空白草稿'
        return
      }
      const at = new Date().toISOString()
      localStorage.setItem(storageKey, JSON.stringify({ version: 1, value, at }))
      previous = JSON.stringify(value)
      savedAt.value = at
      state.value = '已自动保存到此浏览器'
    } catch { state.value = '自动保存失败，请保存到作品或导出' }
  }
  function discard() {
    candidate.value = undefined
    clearTimeout(timer)
    try { localStorage.removeItem(storageKey) } catch { /* Storage can be unavailable. */ }
    previous = JSON.stringify(read())
    state.value = '已丢弃本地草稿'
  }
  function archived() {
    discard()
    state.value = '已保存到作品'
    savedAt.value = new Date().toISOString()
  }
  async function recover() {
    if (!candidate.value || !allowed()) return
    if (!ready()) { state.value = '正在加载，请稍后恢复'; return }
    try {
      await restore(JSON.parse(JSON.stringify(candidate.value.value)))
      candidate.value = undefined
      state.value = '已恢复上次编辑'
      flush()
    } catch { state.value = '草稿无法恢复，请丢弃后读取已保存作品' }
  }
  watch(() => ready() ? JSON.stringify(read()) : '', value => {
    if (!value) return
    if (!initialized) { initialized = true; previous = value; return }
    if (value === previous || !allowed() || candidate.value) return
    state.value = '正在保存草稿…'
    clearTimeout(timer)
    timer = setTimeout(flush, 900)
  }, { immediate: true })
  const stop = auth.onPrivateReset(() => { flush(); blocked = true; clearTimeout(timer); candidate.value = undefined })
  window.addEventListener('pagehide', flush)
  window.addEventListener('beforeunload', flush)
  onBeforeUnmount(() => { flush(); clearTimeout(timer); stop(); window.removeEventListener('pagehide', flush); window.removeEventListener('beforeunload', flush) })
  return { candidate, state, savedAt, recover, discard, archived, flush, hasRecovery: computed(() => !!candidate.value) }
}
