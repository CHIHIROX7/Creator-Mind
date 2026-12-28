import { createPinia, setActivePinia } from 'pinia'
import { flushPromises, mount, type VueWrapper } from '@vue/test-utils'
import { routeLocationKey } from 'vue-router'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { worksApi } from '@/api/works'
import CreationView from './CreationView.vue'
import { useAuthStore } from '@/stores/auth'
import { useDraftsStore } from '@/stores/drafts'

const content = { type: 'doc', content: [{ type: 'paragraph', content: [{ type: 'text', text: '编辑正文' }] }] }

function mountCreation(query: Record<string, string> = {}) {
  return mount(CreationView, {
    global: { provide: { [routeLocationKey]: { query } } },
  })
}

describe('creation draft authentication boundary', () => {
  let auth: ReturnType<typeof useAuthStore>
  let wrapper: VueWrapper | undefined
  beforeEach(() => {
    vi.stubGlobal('BroadcastChannel', undefined)
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('offline')))
    setActivePinia(createPinia())
    auth = useAuthStore()
    auth.user = { id: 'user-a', username: 'user_a' }
    auth.status = 'authenticated'
  })
  afterEach(() => { wrapper?.unmount(); auth.$dispose(); vi.restoreAllMocks(); vi.unstubAllGlobals() })
  it('recovers title and JSON only for the confirmed same identity', async () => {
    useDraftsStore().saveCreation('user-a', '我的标题', content)
    wrapper = mountCreation()
    await flushPromises()
    expect((wrapper.get('#article-title').element as HTMLInputElement).value).toBe('我的标题')
    expect(wrapper.text()).toContain('编辑正文')
    expect(useDraftsStore().creation).toBeNull()
  })
  it('snapshots before editor clears and prevents stale repeated reset from overwriting content', async () => {
    useDraftsStore().saveCreation('user-a', '我的标题', content)
    wrapper = mountCreation()
    await flushPromises()
    auth.invalidate()
    await flushPromises()
    expect(useDraftsStore().creation?.title).toBe('我的标题')
    expect(useDraftsStore().creation?.content.content?.[0].content?.[0].text).toBe('编辑正文')
    await auth.receiveBroadcast({ type: 'changed' })
    expect(useDraftsStore().creation?.title).toBe('我的标题')
  })
  it('explicit logout clears article instead of keeping it as an expired draft', async () => {
    wrapper = mountCreation()
    await flushPromises()
    await wrapper.get('#article-title').setValue('private title')
    await auth.receiveBroadcast({ type: 'logout' })
    expect(useDraftsStore().creation).toBeNull()
    expect((wrapper.get('#article-title').element as HTMLInputElement).value).toBe('')
  })
  it('opens a saved work and positions the requested article paragraph', async () => {
    const work = {
      id: 'work-1', title: '青禾图书馆', content: '第一段介绍。\n\n第二段介绍开放时间。',
      created_at: '2026-11-01T00:00:00Z', updated_at: '2026-11-01T00:00:00Z',
    }
    const getWork = vi.spyOn(worksApi, 'get').mockResolvedValue(work)
    const original = HTMLElement.prototype.scrollIntoView
    const scrollIntoView = vi.fn()
    Object.defineProperty(HTMLElement.prototype, 'scrollIntoView', {
      configurable: true, value: scrollIntoView,
    })
    try {
      wrapper = mountCreation({ workId: work.id, paragraphIndex: '1' })
      await flushPromises()
      expect(getWork).toHaveBeenCalledWith(work.id)
      expect((wrapper.get('#article-title').element as HTMLTextAreaElement).value).toBe(work.title)
      expect(wrapper.get('.ProseMirror').text()).toContain('第二段介绍开放时间。')
      expect(scrollIntoView).toHaveBeenCalledWith({ block: 'center', behavior: 'smooth' })
    } finally {
      if (original) {
        Object.defineProperty(HTMLElement.prototype, 'scrollIntoView', {
          configurable: true, value: original,
        })
      } else Reflect.deleteProperty(HTMLElement.prototype, 'scrollIntoView')
    }
  })
})
