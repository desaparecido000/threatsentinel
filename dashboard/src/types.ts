export interface Alert {
  id: number
  type: string
  src_ip: string | null
  port: number | null
  service: string | null
  metric: string | null
  current: number | null
  baseline: number | null
  ratio: number | null
  count: number | null
  detail: string | null
  severity: string
  technique: string | null
  timestamp: number
  time: string
}

export interface Stats {
  packets_total: number
  alerts_total: number
  uptime_seconds: number
  engine_running: boolean
}

export type Severity = 'critical' | 'high' | 'medium' | 'low'

export const SEVERITY_COLORS: Record<Severity, string> = {
  critical: '#ff4444',
  high: '#ff8800',
  medium: '#ffbb00',
  low: '#00bbff',
}

export const SEVERITY_EMOJI: Record<Severity, string> = {
  critical: '🚨',
  high: '⚠️',
  medium: '🔔',
  low: 'ℹ️',
}

export const TECHNIQUE_LABELS: Record<string, string> = {
  T1046: 'Network Service Discovery',
  T1110: 'Brute Force',
  T1190: 'Exploit Public-Facing Application',
}
