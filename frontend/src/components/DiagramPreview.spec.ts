import { mount } from '@vue/test-utils'
import { afterEach, expect, it, vi } from 'vitest'
import type { Diagram } from '@/api/diagrams'
import DiagramPreview from './DiagramPreview.vue'
import { svgMarkup } from '@/utils/diagramSvg'

afterEach(() => vi.restoreAllMocks())
it('separates editable SVG shapes and text and exports vector content without selection decoration', async () => {
  vi.spyOn(HTMLCanvasElement.prototype, 'getContext').mockReturnValue({ measureText: (s: string) => ({ width: s.length * 12 }) } as CanvasRenderingContext2D)
  const diagram: Diagram = { title: '可编辑图解', template: 'flowchart', input_type: 'work', input_id: '1', source_title: '来源', scope: '全部', evidence: [], nodes: [{ order: 1, heading: '提炼的短标题', text: '<示例 & 文本>', time: null, status: 'supported', evidence_ids: ['E1'] }] }
  const view = mount(DiagramPreview, { props: { diagram } })
  expect(view.get('svg.preview-canvas').text()).toContain('提炼的短标题')
  expect(view.find('canvas').exists()).toBe(false)
  expect(view.get('g[aria-label="节点 1 图形"]').find('rect').exists()).toBe(true)
  await view.get('g[aria-label="节点 1 文字"]').trigger('focus')
  expect(view.text()).toContain('当前选择：节点 1 的文字')
  await view.get('textarea[aria-label="节点正文"]').setValue('编辑后的正文')
  expect(view.get('svg.preview-canvas').text()).toContain('编辑后的正文')
  expect(diagram.nodes[0].status).toBe('needs_review')
  await view.get('g[aria-label="节点 1 文字"]').trigger('dblclick')
  await view.get('textarea[aria-label="画布文字编辑"]').setValue('原位修改')
  await view.get('textarea[aria-label="画布文字编辑"]').trigger('keydown', { key: 'Enter' })
  expect(diagram.nodes[0].text).toBe('原位修改')
  const undo = view.findAll('button').find(b => b.text() === '撤销')!
  await undo.trigger('click')
  expect(diagram.nodes[0].text).toBe('编辑后的正文')
  const background = view.findAll('label').find(l => l.text() === '背景颜色')!
  await background.get('input').setValue('#faf4e8')
  expect(view.get('svg.preview-canvas > rect').attributes('fill')).toBe('#faf4e8')
  const font = view.findAll('label').find(l => l.text().startsWith('全局字体'))!
  await font.get('select').setValue('SimSun')
  expect(view.get('svg.preview-canvas').attributes('font-family')).toContain('SimSun')
  const header = view.findAll('label').find(l => l.text() === '顶部说明')!
  await header.get('input').setValue('自由编辑说明')
  expect(view.get('svg.preview-canvas').text()).toContain('自由编辑说明')
  await view.get('[aria-label="编辑画布标题"]').trigger('click')
  await view.get('textarea[aria-label="画布文字编辑"]').setValue('画布上直接改标题')
  await view.get('textarea[aria-label="画布文字编辑"]').trigger('keydown', { key: 'Enter' })
  expect(diagram.title).toBe('画布上直接改标题')
  expect(view.get('svg.preview-canvas').text()).toContain('画布上直接改标题')
  const bodySpans = view.get('g[aria-label="节点 1 文字"]').findAll('text')[1].findAll('tspan')
  const labelSpans = view.get('g[aria-label="节点 1 文字"]').findAll('text')[0].findAll('tspan')
  const lastLabelY = Number(labelSpans.at(-1)!.attributes('y'))
  expect(Number(bodySpans[0].attributes('y')) - lastLabelY).toBeGreaterThan(30)
  expect(bodySpans.every(span => Number.isFinite(Number(span.attributes('y'))))).toBe(true)
  const output = svgMarkup(view.get<SVGSVGElement>('svg.preview-canvas').element)
  expect(output).toContain('<text')
  expect(output).toContain('<rect')
  expect(output).not.toContain('data-editor-only')
  expect(output).not.toContain('<image')
  view.unmount()
})
