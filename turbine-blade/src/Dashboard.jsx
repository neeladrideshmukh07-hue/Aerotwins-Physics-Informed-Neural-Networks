import { useState } from 'react'
import JetBlade from './JetBlade.jsx'
import Charts from './Charts.jsx'

const tabs = ['Viewer', 'Charts']

export default function Dashboard() {
  const [tab, setTab] = useState('Viewer')

  const tabStyle = (name) => ({
    padding: '14px 22px', background: 'none', border: 'none', cursor: 'pointer',
    fontSize: 15, color: tab === name ? '#fff' : '#8a97a8',
    borderBottom: tab === name ? '3px solid #4da3ff' : '3px solid transparent',
  })

  return (
    <div style={{ position: 'fixed', inset: 0, display: 'flex',
      flexDirection: 'column', background: '#10151c', color: '#fff',
      fontFamily: 'Segoe UI, sans-serif' }}>
      <header style={{ display: 'flex', alignItems: 'center', flexWrap: 'wrap',
        gap: 8, padding: '0 20px', borderBottom: '1px solid #2a3442' }}>
        <strong style={{ fontSize: 20, letterSpacing: 3, marginRight: 24 }}>
          AEROTWIN
        </strong>
        {tabs.map((name) => (
          <button key={name} style={tabStyle(name)} onClick={() => setTab(name)}>
            {name}
          </button>
        ))}
      </header>
      <main style={{ flex: 1, position: 'relative', overflow: 'auto' }}>
        {tab === 'Viewer' ? <JetBlade /> : <Charts />}
      </main>
    </div>
  )
}