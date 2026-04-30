import { api } from './index'

export const objects = {
  list: (params = {}) => {
    const qs = new URLSearchParams()
    if (params.q) qs.set('q', params.q)
    if (params.type) qs.set('type', params.type)
    if (params.domain) qs.set('domain', params.domain)
    if (params.status) qs.set('status', params.status)
    const query = qs.toString()
    return api.get(`/objects${query ? '?' + query : ''}`)
  },
  get: (id) => api.get(`/objects/${id}`),
  stats: () => api.get('/objects/stats'),
  create: (data) => api.post('/objects', data),
  update: (id, data) => api.put(`/objects/${id}`, data),
  delete: (id) => api.delete(`/objects/${id}`),
}

export const relations = {
  list: (params = {}) => {
    const qs = new URLSearchParams()
    if (params.source_id) qs.set('source_id', params.source_id)
    if (params.target_id) qs.set('target_id', params.target_id)
    if (params.relation_type) qs.set('relation_type', params.relation_type)
    if (params.handshake_status) qs.set('handshake_status', params.handshake_status)
    const query = qs.toString()
    return api.get(`/relations${query ? '?' + query : ''}`)
  },
  create: (data) => api.post('/relations', data),
  update: (id, data) => api.put(`/relations/${id}`, data),
  delete: (id) => api.delete(`/relations/${id}`),
}
