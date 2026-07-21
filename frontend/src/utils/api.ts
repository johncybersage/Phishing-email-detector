import axios from 'axios'
import type { ScanResult, ScanSummary, StatsResponse } from '../types'

const api = axios.create({ baseURL: '/api' })

export async function scanEmail(rawEmail: string): Promise<ScanResult> {
  const { data } = await api.post('/scan', { raw_email: rawEmail })
  return data
}

export async function uploadEmail(file: File): Promise<ScanResult> {
  const form = new FormData()
  form.append('file', file)
  const { data } = await api.post('/upload', form)
  return data
}

export async function getHistory(skip = 0, limit = 20): Promise<ScanSummary[]> {
  const { data } = await api.get('/history', { params: { skip, limit } })
  return data
}

export async function getStats(): Promise<StatsResponse> {
  const { data } = await api.get('/stats')
  return data
}

export function downloadReport(scanId: string) {
  window.open(`/api/download-report/${scanId}`, '_blank')
}
