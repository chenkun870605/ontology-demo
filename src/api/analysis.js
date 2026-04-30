import { api } from './index'

export const analysis = {
  traverse: (params) => {
    const qs = new URLSearchParams()
    qs.set('start_id', params.start_id)
    if (params.direction) qs.set('direction', params.direction)
    if (params.max_depth) qs.set('max_depth', params.max_depth)
    if (params.relation_types) qs.set('relation_types', params.relation_types)
    return api.get(`/analysis/traverse?${qs}`)
  },
  gaps: (params = {}) => {
    const qs = new URLSearchParams()
    if (params.start_id) qs.set('start_id', params.start_id)
    if (params.scope) qs.set('scope', params.scope)
    return api.get(`/analysis/gaps?${qs}`)
  },
  impact: (params) => {
    const qs = new URLSearchParams()
    qs.set('object_id', params.object_id)
    if (params.change_description) qs.set('change_description', params.change_description)
    return api.get(`/analysis/impact?${qs}`)
  },
  validate: (params = {}) => {
    const qs = new URLSearchParams()
    if (params.category) qs.set('category', params.category)
    if (params.domain) qs.set('domain', params.domain)
    return api.get(`/analysis/validate?${qs}`)
  },
}
