interface Props {
  running: boolean
  onToggle: () => void
}

export default function EngineControl({ running, onToggle }: Props) {
  return (
    <div style={styles.bar}>
      <div style={styles.info}>
        <span style={styles.dot(running)} />
        Engine {running ? 'ACTIVE' : 'STOPPED'}
      </div>
      <button
        onClick={onToggle}
        style={{
          ...styles.btn,
          background: running ? '#ff4444' : '#4caf50',
        }}
      >
        {running ? '🛑 Stop Engine' : '▶️ Start Engine'}
      </button>
    </div>
  )
}

const styles: Record<string, any> = {
  bar: {
    display: 'flex', justifyContent: 'space-between', alignItems: 'center',
    padding: '10px 16px', background: '#16213e', borderRadius: '8px',
    marginBottom: '16px', fontFamily: 'monospace',
  },
  info: { display: 'flex', alignItems: 'center', gap: '8px', color: '#ccc', fontSize: '0.9rem' },
  dot: (on: boolean) => ({
    width: '10px', height: '10px', borderRadius: '50%',
    background: on ? '#4caf50' : '#ff4444',
    display: 'inline-block',
    boxShadow: on ? '0 0 8px #4caf50' : '0 0 8px #ff4444',
  }),
  btn: {
    border: 'none', color: 'white', padding: '8px 16px',
    borderRadius: '6px', cursor: 'pointer', fontWeight: 'bold',
    fontSize: '0.85rem',
  },
}
