// BENCHMARK VALUES: replace with real numbers.
// pinnSeconds: measure it (time the trained model predicting at many points).
// cfdSeconds: take it from a real CFD run or a published source.
const BENCHMARK = {
  pinnSeconds: 0.0025,
  cfdSeconds: 4 * 3600,
  measured: false,
}

function format(s) {
  if (s < 1) return `${(s * 1000).toFixed(0)} ms`
  if (s < 60) return `${s.toFixed(1)} s`
  if (s < 3600) return `${(s / 60).toFixed(1)} min`
  return `${(s / 3600).toFixed(1)} h`
}

// Log scale, because the two times differ by orders of magnitude
function barWidth(value, min, max) {
  const span = Math.log10(max) - Math.log10(min) + 1
  return ((Math.log10(value) - Math.log10(min) + 1) / span) * 100
}

function Bar({ label, seconds, color, min, max }) {
  return (
    <div style={{ marginBottom: 18 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between',
        marginBottom: 6 }}>
        <span>{label}</span>
        <strong>{format(seconds)}</strong>
      </div>
      <div style={{ background: '#1b2430', borderRadius: 4, height: 28 }}>
        <div style={{ width: `${barWidth(seconds, min, max)}%`, height: '100%',
          background: color, borderRadius: 4 }} />
      </div>
    </div>
  )
}

export default function Charts() {
  const { pinnSeconds, cfdSeconds, measured } = BENCHMARK
  const min = Math.min(pinnSeconds, cfdSeconds)
  const max = Math.max(pinnSeconds, cfdSeconds)
  const speedup = Math.round(cfdSeconds / pinnSeconds)

  return (
    <div style={{ maxWidth: 720, margin: '0 auto', padding: 24 }}>
      <h2 style={{ marginTop: 0 }}>Time to predict the temperature field</h2>

      {!measured && (
        <div style={{ padding: 12, marginBottom: 20, borderRadius: 4,
          border: '1px solid #b58a1b', background: 'rgba(181,138,27,0.15)' }}>
          Illustrative values, not measured. Replace the numbers in BENCHMARK
          with a real PINN timing and a real CFD benchmark.
        </div>
      )}

      <Bar label="Traditional CFD simulation" seconds={cfdSeconds}
        color="#d9534f" min={min} max={max} />
      <Bar label="PINN inference" seconds={pinnSeconds}
        color="#4da3ff" min={min} max={max} />

      <p style={{ fontSize: 28, margin: '24px 0 4px' }}>
        <strong>{speedup.toLocaleString()}x</strong> faster
      </p>
      <p style={{ opacity: 0.7, marginTop: 0 }}>
        Bars use a logarithmic scale because the two times differ so much.
      </p>
    </div>
  )
}