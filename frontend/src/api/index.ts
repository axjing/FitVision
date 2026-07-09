import axios from 'axios'
import type { TrainingRecord, ActionTemplate, UploadResult } from '../types'

const api = axios.create({
  baseURL: '/api',
})

export async function fetchHealth(): Promise<{ status: string }> {
  const { data } = await api.get('/health')
  return data
}

export async function fetchTemplates(): Promise<ActionTemplate[]> {
  const { data } = await api.get('/templates')
  return data
}

export async function fetchRecords(
  page = 1,
  pageSize = 20,
): Promise<{ items: TrainingRecord[]; total: number; page: number; page_size: number }> {
  const { data } = await api.get('/records', {
    params: { page, page_size: pageSize },
  })
  return data
}

export async function fetchRecordDetail(recordId: number): Promise<TrainingRecord & { details: unknown[] }> {
  const { data } = await api.get(`/records/${recordId}`)
  return data
}

export async function uploadVideo(file: File): Promise<UploadResult> {
  const formData = new FormData()
  formData.append('file', file)

  const { data } = await api.post('/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return data
}

export default api
