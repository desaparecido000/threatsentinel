import { Alert, Severity, SEVERITY_COLORS, SEVERITY_EMOJI, TECHNIQUE_LABELS } from '../types'

interface Props {
  alerts: Alert[]
}

function sev(s: string): Severity {
  if (s === 'critical' || s === 'high' || s === 'medium' || s === 'low') return s
  return 'low'
}

export default function AlertFeed({ alerts }: Props) {
  if (alerts.length === 0) {
    return (
      <div style={styles.empty}>
        <div style={{ fontSize: '3rem' }}>🛡️</div>
        <div>No alerts yet. Start the engine and wait for traffic.</div>
      </div>
    )
  }

  return (
    <div style={styles.container}>
      <h2 style={styles.title}>Live Alert Feed</h2>
      <div style={styles.list}>
        {alerts.map((a) => (
          <div key={a.id} style={{
            ...styles.alert,
            borderLeft: `4px solid ${SEVERITY_COLORS[sev(a.severity)]}`,
          }}>
            <div style={styles.header}>
              <span>{SEVERITY_EMOJI[sev(a.severity)]} <strong>{a.type.replace('_', ' ').toUpperCase()}</strong></span>
              <span style={{ ...styles.severity, color: SEVERITY_COLORS[sev(a.severity)] }}>
                {a.severity.toUpperCase()}
              </span>
            </div>
            <div style={styles.body}>
              {a.src_ip && <div>🌐 {a.src_ip}</div>}
              {a.count && <div>📊 {a.count} ports</div>}
              {a.ratio && <div>🔺 {a.ratio.toFixed(1)}x baseline</div>}
              {a.detail && <div>📝 {a.detail}</div>}
              {a.technique && (
                <div style={styles.mitre}>
                  🎯 {a.technique} — {TECHNIQUE_LABELS[a.technique] || 'Unknown'}
                </div>
              )}
              <div style={styles.time}>{a.time}</div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

const styles: Record<string, React.CSSProperties> = {
  container: { flex: 1, display: 'flex', flexDirection: 'column', minWidth: 0 },
  title: { margin: '0 0 12px 0', fontSize: '1.1rem', color: '#ccc' },
  list: { flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '8px' },
  alert: {
    background: '#1a1a2e', borderRadius: '6px', padding: '10px 14px',
    fontFamily: 'monospace', fontSize: '0.85rem',
  },
  header: { display: 'flex', justifyContent: 'space-between', marginBottom: '6px' },
  severity: { fontWeight: 'bold' },
  body: { display: 'flex', flexDirection: 'column', gap: '2px', color: '#aaa' },
  mitre: { color: '#7c7cff', marginTop: '4px' },
  time: { color: '#666', fontSize: '0.75rem', marginTop: '4px' },
  empty: {
    flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center',
    justifyContent: 'center', gap: '12px', color: '#666', fontStyle: 'italic',
  },
}
