import { request } from './client'
import type { Diagram } from './diagrams'
import type { GuideCard } from './guides'
import type { JSONContent } from '@tiptap/vue-3'

export interface SavedGuide { work_id: string; cards: GuideCard[]; needs_review: boolean[] }
export interface Project { id: string; title: string; created_at: string }
export interface WorkDetails {
  project_id?: string | null
  kind?: 'article' | 'diagram' | 'guide'
  data?: Diagram | SavedGuide | { doc: JSONContent } | null
}
export interface WorkPayload extends WorkDetails { title: string; content: string }

export interface Work extends WorkDetails {
  id: string
  title: string
  content: string
  created_at: string
  updated_at: string
}

export const worksApi = {
  projects: () => request<Project[]>('/works/projects', {}, { private: true }),
  createProject: (title: string) => request<Project>('/works/projects', { method: 'POST', body: JSON.stringify({ title }) }, { private: true }),
  renameProject: (id: string, title: string) => request<Project>(`/works/projects/${id}`, { method: 'PATCH', body: JSON.stringify({ title }) }, { private: true }),
  list: (offset = 0) => request<Work[]>(offset ? `/works?offset=${offset}` : '/works', {}, { private: true }),
  get: (id: string) => request<Work>(`/works/${id}`, {}, { private: true }),
  create: (title: string, content: string, details: WorkDetails = {}) => request<Work>('/works', {
    method: 'POST', body: JSON.stringify({ title, content, ...details }),
  }, { private: true }),
  update: (id: string, title: string, content: string, details: WorkDetails = {}) => request<Work>(`/works/${id}`, {
    method: 'PUT', body: JSON.stringify({ title, content, ...details }),
  }, { private: true }),
  remove: (id: string) => request<void>(`/works/${id}`, { method: 'DELETE' }, { private: true }),
}
