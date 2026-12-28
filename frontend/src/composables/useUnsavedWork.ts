import { onBeforeUnmount, ref } from 'vue'
import { onBeforeRouteLeave, onBeforeRouteUpdate } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

export function useUnsavedWork(dirty: () => boolean) {
  const open = ref(false)
  const leaving = ref(false)
  let resolve: ((allowed: boolean) => void) | undefined
  const guard = () => {
    if (!useAuthStore().authenticated || !dirty()) return true
    if (resolve) return false
    open.value = leaving.value = true
    return new Promise<boolean>(done => { resolve = done })
  }
  function finish(allowed: boolean) {
    open.value = leaving.value = false
    resolve?.(allowed)
    resolve = undefined
  }
  function beforeUnload(event: BeforeUnloadEvent) {
    if (!dirty()) return
    event.preventDefault()
    event.returnValue = ''
  }
  const unregisterLogout = useAuthStore().beforeLogout(() => Promise.resolve(guard()))
  onBeforeRouteLeave(guard)
  onBeforeRouteUpdate(guard)
  window.addEventListener('beforeunload', beforeUnload)
  onBeforeUnmount(() => { unregisterLogout(); window.removeEventListener('beforeunload', beforeUnload); finish(false) })
  return { open, leaving, finish }
}
