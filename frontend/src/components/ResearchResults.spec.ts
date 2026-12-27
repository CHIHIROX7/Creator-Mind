import { mount } from '@vue/test-utils'
import { expect, it } from 'vitest'
import ResearchResults from './ResearchResults.vue'

it('links the checked claim to the cited passage and flags image analysis', () => {
  const wrapper = mount(ResearchResults, { props: {
    sources: [{ evidence_id: 'E1', source_id: 's1', chunk_id: 'c1', title: '场馆年报',
      excerpt: '青禾图书馆于2024年开放。', page_number: 3, start_offset: 0, end_offset: 14,
      origin: 'image_analysis' }],
    verification: { status: 'partial', verification_notes: [
      { status: 'partial', claim: '青禾图书馆于2025年开放', message: '请核实', evidence_ids: ['E1'] },
    ] },
  } })
  expect(wrapper.text()).toContain('部分支持或存疑')
  expect(wrapper.text()).toContain('第 3 页')
  expect(wrapper.text()).toContain('核对原图')
  expect(wrapper.get('a').attributes('href')).toBe('#' + wrapper.get('article[id]').attributes('id'))
  expect(wrapper.get('blockquote').text()).toContain('2024')
})

it('handles workflow output with no sources or claim', () => {
  const wrapper = mount(ResearchResults, { props: { sources: [], verification: {
    status: 'not_verified', verification_notes: [{ status: 'not_verified', message: '暂无来源' }],
  } } })
  expect(wrapper.text()).toContain('当前资料无法核实')
  expect(wrapper.text()).toContain('未找到相关资料')
  expect(wrapper.find('a').exists()).toBe(false)
})
