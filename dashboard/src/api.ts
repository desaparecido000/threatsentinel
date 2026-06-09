import { Alert, Stats } from './types'

const BASE = '/api'

export async function fetchAlerts(limit = 50): Promise<Alert[]> {
  const r = await fetch(`${BASE}/alerts?limit=${limit}`)
  if (!r.ok) throw new Error('Failed to fetch alerts')
  return r.json()
}

export async function fetchStats(): Promise<Stats> {
  const r = await fetch(`${BASE}/stats`)
  if (!r.ok) throw new Error('Failed to fetch stats')
  return r.json()
}

export function connectAlertSSE(onAlert: (a: Alert) => void): EventSource {
  const es = new EventSource(`${BASE}/alerts/stream`)
  es.onmessage = (e) => {
    try {
      const alert = JSON.parse(e.data) as Alert
      onAlert(alert)
    } catch { }
  }
  return es
}

export function connectStatsSSE(onStats: (s: Stats) => void): EventSource {
  const es = new EventSource(`${BASE}/stats/stream`)
  es.onmessage = (e) => {
    try {
      const stats = JSON.parse(e.data) as Stats
      onStats(stats)
    } catch { }
  }
  return es
}
