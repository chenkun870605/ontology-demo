import { api, setToken } from './index'

export async function login(username, password) {
  const data = await api.post('/auth/login', { username, password })
  setToken(data.access_token)
  return data
}

export async function getMe() {
  return api.get('/auth/me')
}
