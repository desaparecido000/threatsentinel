import { Stats } from '../types'

interface Props {
  stats: Stats
}

function fmt(n: number): string {
  return n.toLocaleString()
}

function uptime(seconds: number): string {
  const h = Math.floor(seconds / 3600)
  const m = Math.floor((seconds % 3600) / 60)
  const s = seconds % 60
  return `${h}h ${m}m ${s}s`
}

export default function StatsPanel({ stats }: Props) {
  return (
    <div style={styles.grid}>
      <StatCard label="Packets Captured" value={fmt(stats.packets_total)} color="#4fc3f7" />
      <StatCard label="Total Alerts" value={fmt(stats.alerts_total)} color="#ff8a65" />
      <StatCard label="Uptime" value={uptime(stats.uptime_seconds)} color="#81c784" />
      <StatCard label="Engine Status" value={stats.engine_running ? 'RUNNING' : 'STOPPED'} color={stats.engine_running ? '#81c784' : '#ff8a65'} />
    </div>
  )
}

function StatCard({ label, value, color }: { label: string; value: string; color: string }) {
  return (
    <div style={styles.card}>
      <div style={{ ...styles.value, color }}>{value}</div>
      <div style={styles.label}>{label}</div>
    </div>
  )
}

const styles: Record<string, React.CSSProperties> = {
  grid: {
    display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)',
    gap: '12px', marginBottom: '16px',
  },
  card: {
    background: '#1a1a2e', borderRadius: '8px', padding: '16px',
    textAlign: 'center', fontFamily: 'monospace',
  },
  value: { fontSize: '1.5rem', fontWeight: 'bold', marginBottom: '4px' },
  label: { fontSize: '0.75rem', color: '#888' },
}
