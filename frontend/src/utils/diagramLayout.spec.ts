import { expect, it, vi } from 'vitest'
import type { Diagram } from '@/api/diagrams'
import { drawDiagram, wrap } from './diagramLayout'
import { exportPng } from './diagramExport'

it('wraps long Chinese labels without splitting Unicode characters', () => {
  const text = '中文时间线🌿中文'
  const lines = wrap(text, 3, s => Array.from(s).length)
  expect(lines.join('')).toBe(text)
  expect(lines.every(s => Array.from(s).length <= 3)).toBe(true)
})

it.each([false, true])('keeps long labels and source footnotes inside the canvas, portrait %s', vertical => {
  const draw = vi.fn()
  const noop = () => {}
  const ctx = { scale: noop, translate: noop, fillRect: noop, beginPath: noop, arc: noop,
    roundRect: noop, moveTo: noop, lineTo: noop, closePath: noop, stroke: noop,
    fill: noop, fillText: draw, measureText: (s: string) => ({ width: s.length * 24 }) }
  const canvas = { getContext: () => ctx } as unknown as HTMLCanvasElement
  const data: Diagram = {
    title: '标题'.repeat(30), input_id: 'w', input_type: 'work', template: 'timeline',
    scope: '全部', evidence: [], source_title: '来源'.repeat(120),
    nodes: Array.from({ length: 10 }, (_, i) => ({
      order: i + 1, time: '2024年', status: 'needs_review', text: '步骤'.repeat(40), evidence_ids: ['E1'],
    })),
  }
  drawDiagram(canvas, data, vertical)
  expect(canvas.height > canvas.width).toBe(vertical)
  expect(draw.mock.calls.filter(([s]) => s === '待核对 E1')).toHaveLength(10)
  expect(draw.mock.calls.some(([s]) => s.startsWith('来源 ·'))).toBe(true)
  expect(draw.mock.calls.every(([, x, y]) => x >= 0 && y >= 0 && y < canvas.height)).toBe(true)
})

it('renders every node shape while keeping labels and evidence in the shared preview/export canvas', () => {
  const lineTo = vi.fn()
  const draw = vi.fn()
  const noop = () => {}
  const ctx = { scale: noop, translate: noop, fillRect: noop, beginPath: noop, arc: noop,
    roundRect: noop, moveTo: noop, lineTo, closePath: noop, stroke: noop,
    fill: noop, fillText: draw, measureText: (s: string) => ({ width: s.length * 12 }) }
  const canvas = { getContext: () => ctx } as unknown as HTMLCanvasElement
  const shapes = ['rounded', 'pill', 'diamond', 'hexagon', 'document'] as const
  const data: Diagram = {
    title: '节点形状', input_id: 'w', input_type: 'work', template: 'flowchart',
    scope: '全部', evidence: [], source_title: '来源',
    nodes: shapes.map((shape, i) => ({ order: i + 1, time: null, status: 'supported',
      text: '节点内容', evidence_ids: ['E1'], shape })),
  }
  data.nodes[0].position = { x: 800, y: 400 }
  data.nodes[0].width = 360
  data.nodes[0].font_size = 28
  const layout = drawDiagram(canvas, data, false)
  expect(layout.nodes[0]).toMatchObject({ x: 800, y: 400, width: 360 })
  expect(layout.width).toBeGreaterThanOrEqual(1208)
  expect(lineTo).toHaveBeenCalled()
  expect(draw.mock.calls.filter(([text]) => text === '节点内容')).toHaveLength(shapes.length)
})

it('downloads the rendered canvas as PNG', async () => {
  const click = vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(() => {})
  vi.stubGlobal('URL', { createObjectURL: () => 'blob:test', revokeObjectURL: vi.fn() })
  vi.useFakeTimers()
  try {
    const toBlob = vi.fn(cb => cb(new Blob()))
    await exportPng({ toBlob } as unknown as HTMLCanvasElement, '花园')
    expect(toBlob).toHaveBeenCalledWith(expect.any(Function), 'image/png')
    expect(click).toHaveBeenCalledOnce()
    vi.runAllTimers()
  } finally {
    click.mockRestore()
    vi.useRealTimers()
    vi.unstubAllGlobals()
  }
})
