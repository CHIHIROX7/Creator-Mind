import { flushPromises, mount } from '@vue/test-utils'
import { expect, it, vi } from 'vitest'

import { api, type Source } from '../api/client'
import LibraryView from './LibraryView.vue'

it('keeps a failed edit available for retry and clears the link on empty input', async () => {
  const source: Source = {
    id: 'note', filename: '笔记.md', title: '笔记', kind: 'fact', content_type: 'text/markdown',
    status: 'ready', version: 1, source_url: null, size_bytes: 24, error: null,
    created_at: '2026-12-01T00:00:00Z', updated_at: '2026-12-01T00:00:00Z',
  }
  const url = 'https://example.org/notes'
  vi.spyOn(api, 'listSources').mockResolvedValue([source])
  const update = vi.spyOn(api, 'updateSourceLink')
    .mockRejectedValueOnce(new Error('暂时无法保存'))
    .mockResolvedValueOnce({ ...source, source_url: url })
    .mockResolvedValueOnce(source)
  const wrapper = mount(LibraryView)
  try {
    await flushPromises()
    await wrapper.get('tbody button').trigger('click')
    await wrapper.get('#edit-link').setValue(url)
    await wrapper.get('article form').trigger('submit')
    await flushPromises()
    expect(wrapper.get('article [role="alert"]').text()).toContain('暂时无法保存')
    expect(wrapper.get<HTMLInputElement>('#edit-link').element.value).toBe(url)
    await wrapper.get('article form').trigger('submit')
    await flushPromises()
    expect(wrapper.get('tbody a').attributes('href')).toBe(url)
    await wrapper.get('tbody button').trigger('click')
    await wrapper.get('#edit-link').setValue('')
    await wrapper.get('article form').trigger('submit')
    await flushPromises()
    expect(update).toHaveBeenLastCalledWith('note', null)
    expect(wrapper.get('tbody').text()).toContain('本地文件')
  } finally {
    wrapper.unmount()
    vi.restoreAllMocks()
  }
})
