import { api } from './index'

export const objectTypes = {
  list: () => api.get('/schema/object-types'),
  get: (id) => api.get(`/schema/object-types/${id}`),
  create: (data) => api.post('/schema/object-types', data),
  update: (id, data) => api.put(`/schema/object-types/${id}`, data),
  delete: (id) => api.delete(`/schema/object-types/${id}`),
}

export const relationTypes = {
  list: () => api.get('/schema/relation-types'),
  create: (data) => api.post('/schema/relation-types', data),
  update: (id, data) => api.put(`/schema/relation-types/${id}`, data),
  delete: (id) => api.delete(`/schema/relation-types/${id}`),
}

export const constraints = {
  list: () => api.get('/schema/constraints'),
  create: (data) => api.post('/schema/constraints', data),
  update: (id, data) => api.put(`/schema/constraints/${id}`, data),
  delete: (id) => api.delete(`/schema/constraints/${id}`),
}
