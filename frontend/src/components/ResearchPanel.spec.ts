import { flushPromises, mount } from '@vue/test-utils'
import { expect, it, vi } from 'vitest'
import { request } from '@/api/client'
import ResearchPanel from './ResearchPanel.vue'

vi.mock('@/api/client', () => ({ request: vi.fn() }))

it('keeps citation order and clears stale results on edits', async () => {
  const evidence = ['b', 'a'].map((chunk_id, i) => ({
    chunk_id, source_id: 'source-' + i, evidence_id: 'E' + (i + 1), title: '年报', excerpt: '图书馆开放',
  }))
  vi.mocked(request).mockResolvedValueOnce({ evidence }).mockResolvedValueOnce({
    status: 'verified', verification_notes: [{ status: 'verified', message: '原文一致' }],
  })
  const panel = mount(ResearchPanel, { props: { materials: [] } })
  await panel.get('input').setValue('图书馆')
  await panel.get('form').trigger('submit')
  await flushPromises()
  await panel.get('textarea').setValue('图书馆开放[1]')
  const verify = panel.get('fieldset > div > button')
  expect(verify.text()).toBe('核查正文')
  await verify.trigger('click')
  await flushPromises()
  expect(request).toHaveBeenLastCalledWith('/sources/verify', {
    method: 'POST', body: JSON.stringify({ text: '图书馆开放[1]', source_ids: ['source-0', 'source-1'], chunk_ids: ['b', 'a'] }),
  }, { private: true })
  expect(panel.text()).toContain('原文一致')
  await panel.get('textarea').setValue('已修改')
  expect(panel.text()).not.toContain('原文一致')
  vi.mocked(request).mockRejectedValueOnce(new Error('证据已不可用，请重新检索'))
  await verify.trigger('click')
  await flushPromises()
  expect(panel.get('[role="alert"]').text()).toContain('重新检索')
  expect(panel.get('textarea').element.value).toBe('已修改')
  await panel.get('input').setValue('新主题')
  expect(panel.find('blockquote').exists()).toBe(false)
})
