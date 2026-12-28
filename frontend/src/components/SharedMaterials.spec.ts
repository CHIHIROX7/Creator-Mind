import { flushPromises, mount } from '@vue/test-utils'
import { afterEach, expect, it, vi } from 'vitest'
import { request } from '@/api/client'
import SharedMaterials from './SharedMaterials.vue'
vi.mock('@/api/client', () => ({ request: vi.fn() }))
afterEach(() => vi.restoreAllMocks())
it('filters shared categories, previews licensing and imports a private source', async () => {
  Object.defineProperty(HTMLDialogElement.prototype, 'showModal', { configurable: true, value: vi.fn() })
  Object.defineProperty(HTMLDialogElement.prototype, 'close', { configurable: true, value: vi.fn() })
  const item = { id: 'music', category: '音乐', title: '节奏知识卡', summary: '基础概念', content: '知识卡正文', source_url: 'https://example.com', license_url: 'https://example.com/license', resource_license: '外部素材逐项查看', content_license: '本站知识卡CC0', content_license_url: 'https://creativecommons.org/publicdomain/zero/1.0/' }
  vi.mocked(request).mockResolvedValueOnce([item, { ...item, id: 'art', category: '美术', title: '绘画知识卡' }]).mockResolvedValueOnce({ id: 'private-1', title: item.title })
  const view = mount(SharedMaterials)
  await flushPromises()
  await view.findAll('button').find(b => b.text() === '音乐')!.trigger('click')
  expect(view.findAll('.shared-card')).toHaveLength(1)
  await view.findAll('button').find(b => b.text() === '预览')!.trigger('click')
  await flushPromises()
  expect(view.get('dialog').text()).toContain('外部素材逐项查看')
  await view.findAll('button').find(b => b.text() === '加入我的素材并建立索引')!.trigger('click')
  await flushPromises()
  expect(request).toHaveBeenLastCalledWith('/shared-materials/music/import', { method: 'POST' }, { private: true })
  expect(view.emitted('imported')?.[0]).toEqual([{ id: 'private-1', title: item.title }])
  view.unmount()
})
