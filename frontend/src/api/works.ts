import { request } from './client'

export interface Work {
  id: string
  title: string
  content: string
  created_at: string
  updated_at: string
}

export const worksApi = {
  list: () => request<Work[]>('/works', {}, { private: true }),
  get: (id: string) => request<Work>(`/works/${id}`, {}, { private: true }),
  create: (title: string, content: string) => request<Work>('/works', {
    method: 'POST', body: JSON.stringify({ title, content }),
  }, { private: true }),
  update: (id: string, title: string, content: string) => request<Work>(`/works/${id}`, {
    method: 'PUT', body: JSON.stringify({ title, content }),
  }, { private: true }),
  remove: (id: string) => request<void>(`/works/${id}`, { method: 'DELETE' }, { private: true }),
}
