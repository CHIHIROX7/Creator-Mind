import { request } from './client'

export interface GuideEvidence {
  evidence_id: string
  source_id: string
  chunk_id: string
  title: string
  excerpt: string
  page_number: number | null
  section: string | null
  origin: 'document' | 'image_analysis'
}

export type GuideVerificationStatus = 'verified' | 'partial' | 'not_verified'

export interface GuideVerification {
  status: GuideVerificationStatus
  verification_notes: Array<{
    claim: string
    status: GuideVerificationStatus
    message: string
    evidence_ids: string[]
  }>
}

export interface GuideCard {
  status: 'completed' | 'failed'
  failed_step: 'research' | 'writer' | 'verification' | null
  question: string
  paragraph_index: number
  paragraph_text: string
  short_answer: string | null
  explanation: string | null
  evidence: GuideEvidence[]
  verification: GuideVerification | null
  error_message: string | null
}

export interface GuideResponse {
  status: 'completed' | 'partial' | 'failed'
  work_id: string
  work_title: string
  cards: GuideCard[]
}

export interface GuideRequest {
  work_id: string
  source_ids: string[] | null
  audience: string
  card_count: number
  mode: 'keyword' | 'semantic'
}

export interface GuideCardRetryRequest {
  work_id: string
  source_ids: string[] | null
  audience: string
  mode: 'keyword' | 'semantic'
  question: string
  paragraph_index: number
}

export const guidesApi = {
  generate: (input: GuideRequest) => request<GuideResponse>('/guides/generate', {
    method: 'POST', body: JSON.stringify(input),
  }, { private: true }),
  retryCard: (input: GuideCardRetryRequest) => request<GuideCard>('/guides/retry-card', {
    method: 'POST', body: JSON.stringify(input),
  }, { private: true }),
  verify: (text: string, chunkIds: string[]) => request<GuideVerification>('/sources/verify', {
    method: 'POST', body: JSON.stringify({ text, chunk_ids: chunkIds }),
  }, { private: true }),
}
