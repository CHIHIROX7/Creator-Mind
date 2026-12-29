import { request } from './client'

export interface DiagramInput {
  additional_inputs?: { input_type: 'work' | 'source' | 'shared'; input_id: string }[]
  input_type: 'work' | 'source' | 'shared'
  input_id: string
  template: 'auto' | 'flowchart' | 'timeline' | 'outline'
  focus: string
  shared_categories?: string[] | null
}

export interface DiagramNode {
  heading?: string | null
  order: number
  text: string
  time: string | null
  evidence_ids: string[]
  status: 'supported' | 'needs_review'
  label_override?: string | null
  note_override?: string | null
  fill?: string
  stroke?: string
  text_color?: string
  bold?: boolean
  italic?: boolean
  font_family?: string | null
  text_offset?: { x: number; y: number } | null
  height?: number
  width?: number
  font_size?: number
  position?: { x: number; y: number } | null
  shape?: DiagramNodeShape
}

export type DiagramNodeShape = 'rounded' | 'pill' | 'diamond' | 'hexagon' | 'document'

export const diagramNodeShapes: { value: DiagramNodeShape; label: string }[] = [
  { value: 'rounded', label: '圆角框' },
  { value: 'pill', label: '胶囊形' },
  { value: 'diamond', label: '菱形' },
  { value: 'hexagon', label: '六边形' },
  { value: 'document', label: '文档形' },
]

export interface Diagram extends Omit<DiagramInput, 'focus'> {
  connections?: { color?: string; line_width?: number; label: string; bend?: { x: number; y: number } | null; dashed?: boolean; arrow?: boolean }[]
  appearance?: { background?: string; pattern?: 'plain' | 'grid' | 'dots'; font_family?: string; text_color?: string; accent_color?: string; title_color?: string; title_size?: number; header_text?: string | null; footer_text?: string | null }
  orientation?: 'horizontal' | 'vertical'
  title: string
  source_title: string
  scope: string
  nodes: DiagramNode[]
  evidence: { id: string; location: string; excerpt: string; chunk_id: string | null; source_url?: string | null }[]
}

export function generateDiagram(input: DiagramInput, signal: AbortSignal) {
  return request<Diagram>('/diagrams/generate', {
    method: 'POST', body: JSON.stringify(input), signal,
  }, { private: true })
}
