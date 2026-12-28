import type { Diagram } from '@/api/diagrams'

export function wrap(text: string, width: number, measure: (s: string) => number) {
  const lines: string[] = []
  let line = ''
  for (const c of text.trim().replace(/\s+/g, ' ')) {
    if (line && measure(line + c) > width) {
      lines.push(line)
      line = ''
    }
    line += c
  }
  return [...lines, line]
}

const font = '"Microsoft YaHei", "PingFang SC", "Noto Sans SC", sans-serif'
const ink = '#153832'
const green = '#117263'
const amber = '#99490c'

// Measure and draw on the same canvas so export and preview use identical line breaks.
export function drawDiagram(canvas: HTMLCanvasElement, data: Diagram, vertical: boolean) {
  const ctx = canvas.getContext('2d')
  if (!ctx) throw new Error('浏览器不支持画布')
  const timeline = data.template === 'timeline'
  const width = vertical ? 620 : 1140
  const cols = vertical ? 1 : Math.min(data.nodes.length, 4)
  const gap = 32
  const card = (width - 96 - gap * (cols - 1)) / cols
  const style = (size: number, bold = false) => (bold ? '600 ' : '400 ') + size + 'px ' + font
  const lines = (text: string, max: number, size: number, bold = false) => {
    ctx.font = style(size, bold)
    return wrap(text, max, s => ctx.measureText(s).width)
  }
  const title = lines(data.title || '未命名图解', width - 96, 32, true)
  const foot = lines('来源 · ' + data.source_title + '    /    ' + data.scope, width - 96, 16)
  const start = 95 + title.length * 44
  let bottom = start
  const cards = data.nodes.map((n, i) => {
    const shape = n.shape || 'rounded'
    const label = timeline ? n.time || '时间待核对' : '步骤 ' + String(i + 1).padStart(2, '0')
    const textWidth = shape === 'diamond' ? card * 0.52 : card - (shape === 'hexagon' ? 68 : 44)
    const head = lines(label, textWidth, 18, true)
    const body = timeline && n.time && n.text.startsWith(n.time)
      ? n.text.slice(n.time.length).replace(/^[\s：:，,、—-]+/, '') || n.text
      : n.text
    const text = lines(body || '未填写', textWidth, 20)
    const note = lines([n.status === 'needs_review' ? '待核对' : '', ...n.evidence_ids].filter(Boolean).join('  '), textWidth, 15, true)
    const contentHeight = head.length * 25 + text.length * 30 + note.length * 22 + 16
    return { head, text, note, shape, h: shape === 'diamond' ? Math.max(180, contentHeight + 78) : Math.max(112, contentHeight + 48),
      warn: n.status === 'needs_review', fill: shape === 'diamond' ? '#edf4e7' : shape === 'hexagon' ? '#f7f9f1' : '#fff' }
  })
  const rows = []
  for (let i = 0; i < cards.length; i += cols) {
    const group = cards.slice(i, i + cols)
    const height = Math.max(...group.map(c => c.h))
    rows.push({ group, y: bottom, height })
    bottom += height + gap
  }
  const height = Math.max(vertical ? 830 : 580, bottom + foot.length * 24 + 60)
  const outputWidth = vertical ? width : Math.max(width, Math.ceil(height * 1.25))
  const scale = Math.min(2, 7600 / Math.max(outputWidth, height))
  canvas.width = Math.ceil(outputWidth * scale)
  canvas.height = Math.ceil(height * scale)
  ctx.scale(scale, scale)
  ctx.fillStyle = '#eff6f3'
  ctx.fillRect(0, 0, outputWidth, height)
  ctx.translate((outputWidth - width) / 2, 0)
  ctx.textBaseline = 'top'
  const write = (values: string[], x: number, y: number, size: number, step: number, color: string, bold = false) => {
    ctx.font = style(size, bold)
    ctx.fillStyle = color
    values.forEach((v, i) => ctx.fillText(v, x, y + i * step))
  }
  const shapePath = (shape: string, x: number, y: number, w: number, h: number) => {
    ctx.beginPath()
    if (shape === 'rounded' || shape === 'pill') {
      ctx.roundRect(x, y, w, h, shape === 'pill' ? Math.min(h / 2, w / 2) : 14)
    } else {
      const points = shape === 'diamond'
        ? [[x + w / 2, y], [x + w, y + h / 2], [x + w / 2, y + h], [x, y + h / 2]]
        : shape === 'hexagon'
          ? [[x + 28, y], [x + w - 28, y], [x + w, y + h / 2], [x + w - 28, y + h], [x + 28, y + h], [x, y + h / 2]]
          : [[x, y], [x + w - 24, y], [x + w, y + 24], [x + w, y + h], [x, y + h]]
      ctx.moveTo(points[0][0], points[0][1])
      points.slice(1).forEach(([px, py]) => ctx.lineTo(px, py))
      if (shape === 'document') {
        ctx.moveTo(x + w - 24, y)
        ctx.lineTo(x + w - 24, y + 24)
        ctx.lineTo(x + w, y + 24)
      }
      ctx.closePath()
    }
  }
  write(['CREATOR MIND     /     ' + (timeline ? '时间线' : '流程图')], 48, 30, 15, 20, green, true)
  write(title, 48, 65, 32, 44, ink, true)
  for (const [r, row] of rows.entries()) {
    const reverse = !vertical && r % 2 === 1
    row.group.forEach((c, i) => {
      const x = 48 + (reverse ? cols - i - 1 : i) * (card + gap)
      const y = row.y
      shapePath(c.shape, x, y, card, row.height)
      ctx.fillStyle = c.fill
      ctx.fill()
      ctx.strokeStyle = '#bfd0b1'
      ctx.lineWidth = 2
      ctx.stroke()
      ctx.fillStyle = timeline ? '#37877c' : ink
      if (c.shape !== 'diamond') ctx.fillRect(x + 20, y + 2, 40, 4)
      const textWidth = c.shape === 'diamond' ? card * 0.52 : card - (c.shape === 'hexagon' ? 68 : 44)
      const textX = c.shape === 'diamond' ? x + (card - textWidth) / 2 : x + (c.shape === 'hexagon' ? 34 : 22)
      const contentHeight = c.head.length * 25 + c.text.length * 30 + c.note.length * 22 + 16
      const contentY = c.shape === 'diamond' ? y + (row.height - contentHeight) / 2 : y + 20
      const alignment = c.shape === 'diamond' ? 'center' : 'left'
      ctx.textAlign = alignment
      write(c.head, textX, contentY, 18, 25, green, true)
      write(c.text, textX, contentY + c.head.length * 25 + 8, 20, 30, ink)
      write(c.note, textX, contentY + c.head.length * 25 + 8 + c.text.length * 30 + 8, 15, 22, c.warn ? amber : green, true)
      ctx.textAlign = 'left'
      if (timeline) {
        ctx.beginPath()
        ctx.arc(x + 22, y, 7, 0, Math.PI * 2)
        ctx.fillStyle = green
        ctx.fill()
      }
      if (i + 1 < row.group.length) {
        write([reverse ? '←' : '→'], x + (reverse ? -29 : card + 3), y + row.height / 2 - 13, 25, 26, green)
      } else if (r + 1 < rows.length) {
        write(['↓'], x + card / 2 - 12, y + row.height + 2, 25, 26, green)
      }
    })
  }
  const footerY = height - foot.length * 24 - 25
  ctx.fillStyle = '#b6d1c9'
  ctx.fillRect(48, footerY - 17, width - 96, 1)
  write(foot, 48, footerY, 16, 24, '#375b53')
}
