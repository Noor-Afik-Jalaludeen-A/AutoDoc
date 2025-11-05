import axios from 'axios'

const baseURL = (import.meta.env.VITE_API_BASE || 'http://localhost:8000').replace(/\/$/, '')

export const api = axios.create({ baseURL })

export async function generateDocs(payload) {
  const { data } = await api.post('/api/generate/', payload)
  return data
}

export async function listVersions(repoId) {
  const { data } = await api.get(`/api/repositories/${repoId}/versions/`)
  return data
}

export async function queryRepo(payload) {
  const { data } = await api.post('/api/query/', payload)
  return data
}




