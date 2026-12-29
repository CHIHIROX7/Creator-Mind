import { request } from './client'

export interface Conversation {
  id: string
  title: string
  created_at: string
  updated_at: string
}

export interface Message {
  id: string
  conversation_id: string
  role: 'user' | 'assistant' | 'system'
  content: string
  created_at: string
  request_id?: string | null
  workflow_result?: ChatWorkflow | null
}

export type AgentRole = 'auto' | 'editor' | 'researcher' | 'writer' | 'verifier'
export interface ChatRequest {
  agent_role?: AgentRole
  agent_preferences?: { audience: string; tone: 'natural' | 'concise' | 'formal'; format: string }
  request_id: string
  content: string
  mode: 'auto' | 'chat' | 'create_content' | 'retrieve_material' | 'fact_check'
  use_sources: boolean
  source_ids: string[] | null
  search_mode: 'keyword' | 'semantic'
  shared_material_ids?: string[] | null
  use_web?: boolean
  include_shared?: boolean
  shared_categories?: string[] | null
}

export interface ChatEvidence {
  source_url?: string | null
  evidence_id: string; source_id: string; chunk_id: string; title: string; excerpt: string
  page_number?: number | null; section?: string | null; start_offset: number; end_offset: number
  origin?: 'document' | 'image_analysis'
}
type VerificationStatus = 'verified' | 'partial' | 'not_verified'
export interface ChatWorkflow {
  search_queries?: string[]
  retrieval_warnings?: string[]
  use_web?: boolean
  agent_role?: AgentRole
  activity?: { tool: string; status: 'completed' | 'failed' | 'running' }[]
  status?: string
  intent?: string
  draft?: string
  intent_slots?: { topic?: string }
  request?: ChatRequest
  error_message?: string | null
  retrieved_sources?: ChatEvidence[]
  result?: {
    sources?: ChatEvidence[]
    verification?: { status: VerificationStatus; verification_notes: {
      claim?: string; status: VerificationStatus; evidence_ids?: string[]; message: string
    }[] }
  }
}
export interface ChatReply {
  user_message: Message
  assistant_message: Message | null
  status: 'completed' | 'needs_clarification' | 'failed'
  error_message?: string | null
}

export interface ConversationSummary {
  id: string
  conversation_id: string
  summary: string
  covered_message_id: string | null
  message_count: number
  created_at: string
  updated_at: string
}

export interface AgentMemory {
  id: string
  user_id: string
  conversation_id: string | null
  source_message_id: string | null
  memory_type: 'preference' | 'constraint' | 'fact'
  content: string
  keywords: string[]
  importance: number
  status: 'active' | 'deleted'
  access_count: number
  last_accessed_at: string | null
  created_at: string
  updated_at: string
  deleted_at: string | null
}

export interface ConversationMemory {
  conversation_id: string
  summary: ConversationSummary | null
  short_term_messages: Message[]
  long_term_memories: AgentMemory[]
  context: string
}

function http<T>(path: string, init?: RequestInit): Promise<T> {
  return request<T>(path, init, { private: true })
}

export const conversationsApi = {
  chat: (id: string, body: ChatRequest) => http<ChatReply>(`/conversations/${id}/chat`, {
    method: 'POST', body: JSON.stringify(body),
  }),
  list: () => http<Conversation[]>('/conversations'),
  create: (title = '新对话') => http<Conversation>('/conversations', {
    method: 'POST',
    body: JSON.stringify({ title }),
  }),
  rename: (id: string, title: string) => http<Conversation>(`/conversations/${id}`, {
    method: 'PATCH',
    body: JSON.stringify({ title }),
  }),
  remove: (id: string) => http<void>(`/conversations/${id}`, { method: 'DELETE' }),
  messages: (id: string) => http<Message[]>(`/conversations/${id}/messages`),
  send: (id: string, content: string) => http<Message>(`/conversations/${id}/messages`, {
    method: 'POST',
    body: JSON.stringify({ role: 'user', content }),
  }),
  memory: (id: string) => http<ConversationMemory>(`/conversations/${id}/memory`),
  clearMemory: (id: string) => http<void>(`/conversations/${id}/memory`, { method: 'DELETE' }),
  clearLongTermMemory: () => http<void>('/conversations/memory/long-term', { method: 'DELETE' }),
  deleteLongTermMemory: (id: string, memoryId: string) => http<void>(
    `/conversations/${id}/memory/long-term/${memoryId}`,
    { method: 'DELETE' },
  ),
}
