import { useState, useEffect, useRef, useCallback } from 'react'
import { Alert, Stats } from './types'
import { fetchAlerts, fetchStats, connectAlertSSE, connectStatsSSE } from './api'
import StatsPanel from './components/StatsPanel'
import AlertFeed from './components/AlertFeed'
import EngineControl from './components/EngineControl'

const MAX_ALERTS = 100

export default function App() {
  const [alerts, setAlerts] = useState<Alert[]>([])
  const [stats, setStats] = useState<Stats>({
    packets_total: 0, alerts_total: 0, uptime_seconds: 0, engine_running: false,
  })
  const [engineOn, setEngineOn] = useState(false)
  const alertRef = useRef(alerts)
  alertRef.current = alerts

  const addAlert = useCallback((a: Alert) => {
    setAlerts(prev => [a, ...prev].slice(0, MAX_ALERTS))
  }, [])

  useEffect(() => {
    fetchAlerts(50).then(setAlerts).catch(() => {})
    fetchStats().then(s => { setStats(s); setEngineOn(s.engine_running) }).catch(() => {})

    const esAlert = connectAlertSSE(addAlert)
    const esStats = connectStatsSSE(setStats)

    return () => {
      esAlert.close()
      esStats.close()
    }
  }, [addAlert])

  const toggleEngine = async () => {
    const action = engineOn ? 'stop' : 'start'
    try {
      const r = await fetch('/api/engine/control', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ action }),
      })
      if (r.ok) setEngineOn(!engineOn)
    } catch {}
  }

  return (
    <div style={styles.app}>
      <header style={styles.header}>
        <h1 style={styles.title}>🛡️ ThreatSentinel SOC</h1>
        <span style={styles.subtitle}>Real-time Network Security Monitoring</span>
      </header>

      <EngineControl running={engineOn} onToggle={toggleEngine} />

      <StatsPanel stats={stats} />

      <AlertFeed alerts={alerts} />
    </div>
  )
}

const styles: Record<string, React.CSSProperties> = {
  app: {
    minHeight: '100vh', background: '#0f0f23', color: '#e0e0e0',
    padding: '20px', display: 'flex', flexDirection: 'column',
    fontFamily: '-apple-system, BlinkMacSystemFont, Segoe UI, Roboto, sans-serif',
  },
  header: { textAlign: 'center', marginBottom: '20px' },
  title: { margin: 0, fontSize: '1.8rem', color: '#fff' },
  subtitle: { color: '#888', fontSize: '0.9rem' },
}
