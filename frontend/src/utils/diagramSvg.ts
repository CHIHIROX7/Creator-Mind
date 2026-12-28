import type { Diagram } from '@/api/diagrams'
import { wrap } from './diagramLayout'

export function layoutSvg(data: Diagram) {
  const ctx = document.createElement('canvas').getContext('2d')
  const lines = (text: string, width: number, size: number, family = data.appearance?.font_family || "Microsoft YaHei", bold = false, italic = false) => {
    if (ctx) ctx.font = `${italic ? "italic " : ""}${bold ? "bold " : ""}${size}px "${family}", sans-serif`
    return wrap(text, width, s => ctx ? ctx.measureText(s).width : Array.from(s).length * size)
  }
  const vertical = data.orientation === 'vertical'
  const cols = vertical ? 1 : Math.min(4, Math.max(1, data.nodes.length))
  const baseWidth = vertical ? 524 : 237
  const title = lines(data.title || '未命名图解', vertical ? 524 : 1020, data.appearance?.title_size || 32)
  let top = 110 + title.length * ((data.appearance?.title_size || 32) * 1.4)
  const nodes: { x: number; y: number; width: number; height: number; textX: number; textY: number; body: string[]; label: string; labelLines: string[]; bodyY: number; noteY: number; note: string[] }[] = []
  for (let row = 0; row < data.nodes.length; row += cols) {
    const group = data.nodes.slice(row, row + cols).map((n, i) => {
      const width = n.width || baseWidth
      const size = n.font_size || 20
      const inset = n.shape === 'diamond' ? width * 0.25 : n.shape === 'pill' ? Math.min(width * 0.25, 60) : 30
      const body = lines(n.text || '未填写', width - inset * 2, size, n.font_family || data.appearance?.font_family, n.bold, n.italic)
      const note = lines(n.note_override ?? n.evidence_ids.join(' '), width - inset * 2, 15, n.font_family || data.appearance?.font_family)
      const label = n.label_override ?? n.heading ?? (data.template === 'timeline' ? n.time || '未填写时间' : `${data.template === 'outline' ? '要点' : '步骤'} ${String(row + i + 1).padStart(2, '0')}`)
      const labelLines = lines(label, width - inset * 2, 18, n.font_family || data.appearance?.font_family, true)
      const bodyY = labelLines.length * 26 + size + 12
      const noteY = bodyY + body.length * size * 1.5 + 16
      const contentHeight = noteY + note.length * 22
      const height = Math.max(n.height || 0, 150, n.shape === 'diamond' || n.shape === 'pill' ? contentHeight * 2 + 32 : contentHeight + 48)
      const reverse = !vertical && Math.floor(row / cols) % 2 === 1
      return { x: n.position?.x ?? 48 + (reverse ? cols - i - 1 : i) * (Math.max(baseWidth, ...data.nodes.map(n => n.width || baseWidth)) + 36), y: n.position?.y ?? top, width, height,
        textX: inset + (n.text_offset?.x || 0), textY: (height - contentHeight) / 2 + (n.text_offset?.y || 0), body,
        label, labelLines, bodyY, noteY, note }
    })
    const rowHeight = Math.max(...group.map(n => n.height))
    group.forEach(n => { n.textY += (rowHeight - n.height) / 2; n.height = rowHeight })
    nodes.push(...group)
    top += rowHeight + 44
  }
  const width = Math.max(vertical ? 620 : 1140, ...nodes.map(n => n.x + n.width + 48))
  const footer = lines(data.appearance?.footer_text ?? `来源 · ${data.source_title} / ${data.scope}`, width - 96, 16)
  const height = Math.max(580, ...nodes.map(n => n.y + n.height + 90 + footer.length * 24))
  return { nodes, width, height, title, footer }
}

export function shapePath(shape: string, w: number, h: number) {
  if (shape === 'diamond') return `M${w / 2} 0 L${w} ${h / 2} L${w / 2} ${h} L0 ${h / 2} Z`
  if (shape === 'hexagon') return `M28 0 H${w - 28} L${w} ${h / 2} L${w - 28} ${h} H28 L0 ${h / 2} Z`
  return `M0 0 H${w - 24} L${w} 24 V${h} H0 Z M${w - 24} 0 V24 H${w}`
}

export function svgMarkup(element: SVGSVGElement) {
  const copy = element.cloneNode(true) as SVGSVGElement
  copy.querySelectorAll('[data-editor-only]').forEach(n => n.remove())
  copy.removeAttribute('style')
  return new XMLSerializer().serializeToString(copy)
}
