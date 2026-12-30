// Measured with deepxde_heat.py (unit cube, compared with the exact solution)
const runs = [
  { label: '2,000 Adam steps', error: 0.21 },
  { label: '6,000 Adam steps + L-BFGS', error: 0.003 },
]

export default function AccuracyChart() {
  return (
    <div style={{ maxWidth: 720, margin: '0 auto', padding: 24 }}>
      <h2>PINN accuracy (relative L2 error, lower is better)</h2>
      {runs.map((r) => (
        <div key={r.label} style={{ marginBottom: 18 }}>
          <div>{r.label}: <strong>{r.error}</strong></div>
          <div style={{ height: 24, marginTop: 6, borderRadius: 4,
            background: '#4da3ff', width: `${(r.error / 0.21) * 100}%` }} />
        </div>
      ))}
    </div>
  )
}