import { request } from './client'

export interface DiagramInput {
  input_type: 'work' | 'source'
  input_id: string
  template: 'flowchart' | 'timeline'
  focus: string
}

export interface DiagramNode {
  order: number
  text: string
  time: string | null
  evidence_ids: string[]
  status: 'supported' | 'needs_review'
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
  title: string
  source_title: string
  scope: string
  nodes: DiagramNode[]
  evidence: { id: string; location: string; excerpt: string; chunk_id: string | null }[]
}

export function generateDiagram(input: DiagramInput, signal: AbortSignal) {
  return request<Diagram>('/diagrams/generate', {
    method: 'POST', body: JSON.stringify(input), signal,
  }, { private: true })
}
