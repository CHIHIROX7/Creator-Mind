import { flushPromises, mount } from '@vue/test-utils'
import { afterEach, expect, it, vi } from 'vitest'

import { api, type Source } from '../api/client'
import LibraryView from './LibraryView.vue'

afterEach(() => {
  vi.restoreAllMocks()
})

it('shows indexing failures and refreshes the state after a retry', async () => {
  const failedSource: Source = {
    id: 'material-id',
    filename: '素材.txt',
    content_type: 'text/plain',
    size_bytes: 5,
    source_url: null,
    created_at: '2026-11-30T00:00:00Z',
    index_status: 'failed',
    index_error: '索引服务暂不可用',
  }
  const queuedSource: Source = { ...failedSource, index_status: 'pending', index_error: null }
  const list = vi.spyOn(api, 'listSources')
    .mockResolvedValueOnce([failedSource])
    .mockResolvedValueOnce([{ ...queuedSource, index_status: 'ready' }])
  const retry = vi.spyOn(api, 'retrySourceIndex').mockResolvedValue(queuedSource)
  const wrapper = mount(LibraryView)
  try {
    await flushPromises()
    expect(wrapper.get('tbody').text()).toContain('索引失败')
    expect(wrapper.get('tbody').text()).toContain('索引服务暂不可用')
    await wrapper.get('tbody button').trigger('click')
    await flushPromises()
    expect(retry).toHaveBeenCalledWith(failedSource.id)
    expect(wrapper.get('tbody').text()).toContain('等待索引')
    expect(wrapper.find('tbody button').exists()).toBe(false)

    await wrapper.get('article button').trigger('click')
    await flushPromises()
    expect(list).toHaveBeenLastCalledWith(21, 0)
    expect(wrapper.get('tbody').text()).toContain('可检索')
  } finally {
    wrapper.unmount()
  }
})
