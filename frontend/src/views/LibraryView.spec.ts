import { flushPromises, mount } from '@vue/test-utils'
import { afterEach, expect, it, vi } from 'vitest'

import { api, type Source, type SourceEvidence } from '../api/client'
import LibraryView from './LibraryView.vue'

afterEach(() => {
  vi.useRealTimers()
  vi.restoreAllMocks()
})

it('shows indexing failures and refreshes the state after a retry', async () => {
  vi.useFakeTimers({ toFake: ['setInterval', 'clearInterval'] })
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
    .mockRejectedValueOnce(new Error('连接中断'))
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
    expect(wrapper.get('tbody button').text()).toBe('下载原文件')

    await vi.advanceTimersByTimeAsync(5000)
    expect(wrapper.get('article').text()).toContain('稍后自动重试')
    expect(wrapper.get('tbody').text()).toContain('等待索引')
    await vi.advanceTimersByTimeAsync(5000)
    expect(list).toHaveBeenLastCalledWith(21, 0)
    expect(wrapper.get('tbody').text()).toContain('可检索')
    await vi.advanceTimersByTimeAsync(10000)
    expect(list).toHaveBeenCalledTimes(3)
  } finally {
    wrapper.unmount()
  }
})

it('ignores a late background response after a manual refresh', async () => {
  vi.useFakeTimers({ toFake: ['setInterval', 'clearInterval'] })
  const pending: Source = {
    id: 'new', filename: '导入.txt', content_type: 'text/plain', size_bytes: 10,
    source_url: null, created_at: '2026-12-01T00:00:00Z', index_status: 'pending', index_error: null,
  }
  let finishRefresh!: (rows: Source[]) => void
  const list = vi.spyOn(api, 'listSources')
    .mockResolvedValueOnce([pending])
    .mockReturnValueOnce(new Promise((resolve) => { finishRefresh = resolve }))
    .mockResolvedValueOnce([{ ...pending, index_status: 'ready' }])
  const wrapper = mount(LibraryView)
  try {
    await flushPromises()
    await vi.advanceTimersByTimeAsync(15000)
    expect(list).toHaveBeenCalledTimes(2)
    await wrapper.get('article button').trigger('click')
    await flushPromises()
    finishRefresh([pending])
    await flushPromises()
    expect(wrapper.get('tbody').text()).toContain('可检索')
  } finally {
    wrapper.unmount()
  }
})

it('shows the evidence returned for a trimmed semantic search query', async () => {
  vi.spyOn(api, 'listSources').mockResolvedValue([])
  let resolveSearch!: (result: { evidence: SourceEvidence[] }) => void
  const search = vi.spyOn(api, 'searchSources').mockReturnValue(
    new Promise((resolve) => { resolveSearch = resolve }),
  )
  const download = vi.spyOn(api, 'downloadSource').mockRejectedValue(new Error('文件存储暂不可用'))
  const wrapper = mount(LibraryView)
  try {
    const panel = wrapper.get('section[aria-labelledby="material-search-heading"]')
    const form = panel.get('form')
    await form.get('input').setValue('  资料预算  ')
    await form.trigger('submit')
    expect(search).toHaveBeenCalledWith('资料预算')
    expect(panel.get('[role="status"]').text()).toBe('正在检索素材…')
    expect(form.get('button').attributes('disabled')).toBeDefined()

    resolveSearch({
      evidence: [{
        source_id: 'source-id',
        chunk_id: 'chunk-id',
        filename: '年度报告.pdf',
        source_url: 'https://example.org/report.pdf',
        excerpt: '预算较去年有所增加。',
        page_number: 3,
        section: '预算',
        start_offset: 10,
        end_offset: 20,
        score: 0.9,
      }],
    })
    await flushPromises()
    expect(panel.get('[role="status"]').text()).toBe('找到 1 条相关片段')
    expect(panel.get('li').text()).toContain('年度报告.pdf')
    expect(panel.get('li').text()).toContain('第 3 页')
    expect(panel.get('blockquote').text()).toBe('预算较去年有所增加。')
    expect(panel.get('a').attributes('href')).toBe('https://example.org/report.pdf')
    expect(panel.get('li button').text()).toBe('下载原文件')
    await panel.get('li button').trigger('click')
    await flushPromises()
    expect(download).toHaveBeenCalledWith('source-id')
    expect(wrapper.get('[role="alert"]').text()).toBe('「年度报告.pdf」下载失败：文件存储暂不可用')
  } finally {
    wrapper.unmount()
  }
})

it('distinguishes an empty search from a request error', async () => {
  vi.spyOn(api, 'listSources').mockResolvedValue([])
  vi.spyOn(api, 'searchSources')
    .mockResolvedValueOnce({ evidence: [] })
    .mockRejectedValueOnce(new Error('索引服务暂不可用'))
  const wrapper = mount(LibraryView)
  try {
    const panel = wrapper.get('section[aria-labelledby="material-search-heading"]')
    const form = panel.get('form')
    await form.get('input').setValue('项目计划')
    await form.trigger('submit')
    await flushPromises()
    expect(panel.get('[role="status"]').text()).toBe('没有找到相关素材。')

    await form.trigger('submit')
    await flushPromises()
    expect(panel.get('[role="alert"]').text()).toBe('索引服务暂不可用')
    expect(panel.find('[role="status"]').exists()).toBe(false)
  } finally {
    wrapper.unmount()
  }
})
