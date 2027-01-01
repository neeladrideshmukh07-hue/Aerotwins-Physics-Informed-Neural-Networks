import { useEffect, useMemo, useRef, useState } from 'react'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import * as THREE from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'

const T_COLD = 300      // kelvin
const T_HOT = 900
const DURATION = 10     // seconds of playback

// MOCK temperature: heat enters at the tip (h = 1) and spreads towards the root (h = 0).
// Later, replace this function with values from the PINN.
function mockTemperature(h, t) {
  const d = 1 - h
  const time = Math.max(t, 0.01)
  return T_COLD + (T_HOT - T_COLD) * Math.exp(-(d * d) / (4 * 0.03 * time))
}

let table = null   // PINN predictions, loaded from public/predictions.json

// Uses the PINN table if it is loaded (interpolating between grid points), otherwise the mock formula
function temperature(h, t) {
  if (!table) return mockTemperature(h, t)
  const { heights, times, temps } = table
  const fh = Math.min(Math.max(h, 0), 1) * (heights.length - 1)
  const ft = Math.min(Math.max(t / DURATION, 0), 1) * (times.length - 1)
  const i = Math.min(Math.floor(fh), heights.length - 2)
  const j = Math.min(Math.floor(ft), times.length - 2)
  const a = fh - i, b = ft - j
  return (1 - a) * (1 - b) * temps[j][i] + a * (1 - b) * temps[j][i + 1] +
    (1 - a) * b * temps[j + 1][i] + a * b * temps[j + 1][i + 1]
}

// Colours every vertex of the blade for time t (blue = cold, red = hot)
function paint(geometry, t) {
  const pos = geometry.attributes.position
  let colors = geometry.attributes.color
  if (!colors) {
    colors = new THREE.BufferAttribute(new Float32Array(pos.count * 3), 3)
    geometry.setAttribute('color', colors)
  }
  const c = new THREE.Color()
  for (let i = 0; i < pos.count; i++) {
    const h = pos.getY(i) / 3                     // blade height is 3
    const f = (temperature(h, t) - T_COLD) / (T_HOT - T_COLD)
    c.setHSL((1 - f) * 0.66, 1, 0.5)              // 0.66 = blue, 0 = red
    colors.setXYZ(i, c.r, c.g, c.b)
  }
  colors.needsUpdate = true
}

// Builds the blade by stacking airfoil-shaped slices from bottom to top
function createBlade() {
  const slices = 40, points = 60, height = 3
  const vertices = [], faces = []

  for (let i = 0; i <= slices; i++) {
    const h = i / slices
    const chord = 1.2 - 0.4 * h
    const twist = 0.6 * h

    for (let j = 0; j < points; j++) {
      const a = (j / points) * Math.PI * 2
      const u = (1 + Math.cos(a)) / 2
      const thick = 0.7 * (1 - 0.5 * h) * (0.297 * Math.sqrt(u) -
        0.126 * u - 0.352 * u ** 2 + 0.284 * u ** 3 - 0.103 * u ** 4)
      const curve = 0.6 * u * (1 - u)
      const x = (u - 0.5) * chord
      const z = (curve + Math.sign(Math.sin(a)) * thick) * chord

      vertices.push(
        x * Math.cos(twist) - z * Math.sin(twist),
        h * height,
        x * Math.sin(twist) + z * Math.cos(twist)
      )
    }
  }

  for (let i = 0; i < slices; i++) {
    for (let j = 0; j < points; j++) {
      const a = i * points + j
      const b = i * points + ((j + 1) % points)
      faces.push(a, a + points, b, b, a + points, b + points)
    }
  }

  const top = slices * points
  for (let j = 1; j < points - 1; j++) faces.push(top, top + j, top + j + 1)

  const geometry = new THREE.BufferGeometry()
  geometry.setAttribute('position', new THREE.Float32BufferAttribute(vertices, 3))
  geometry.setIndex(faces)
  geometry.computeVertexNormals()
  return geometry
}

// Random collocation points on the blade surface
function createPoints(geometry, count = 3000) {
  const pos = geometry.attributes.position, index = geometry.index
  const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3()
  const points = []

  for (let n = 0; n < count; n++) {
    const f = Math.floor(Math.random() * index.count / 3) * 3
    a.fromBufferAttribute(pos, index.getX(f))
    b.fromBufferAttribute(pos, index.getX(f + 1))
    c.fromBufferAttribute(pos, index.getX(f + 2))
    let u = Math.random(), v = Math.random()
    if (u + v > 1) { u = 1 - u; v = 1 - v }
    points.push(a.clone().addScaledVector(b.sub(a), u).addScaledVector(c.sub(a), v))
  }
  return new THREE.BufferGeometry().setFromPoints(points)
}

const views = { Front: [0, 0, 8], Side: [8, 0, 0], Top: [0, 8, 0.01] }

function Controls({ view, spin }) {
  const { camera, gl } = useThree()
  const ref = useRef(null)

  useEffect(() => {
    ref.current = new OrbitControls(camera, gl.domElement)
    return () => ref.current.dispose()
  }, [camera, gl])

  useEffect(() => {
    camera.position.set(...views[view.name])
    ref.current.update()
  }, [view, camera])

  useFrame(() => {
    ref.current.autoRotate = spin
    ref.current.update()
  })
  return null
}

function Metal() {
  return <meshStandardMaterial color="#b8bec6" metalness={0.5}
    roughness={0.35} side={THREE.DoubleSide} />
}

function Box({ y, size }) {
  return (
    <mesh position={[0, y, 0]}>
      <boxGeometry args={size} />
      <Metal />
    </mesh>
  )
}

const button = { padding: '10px 18px', background: '#1b2430', color: '#fff',
  border: '1px solid #56657a', borderRadius: 4, cursor: 'pointer' }

export default function JetBlade() {
  const blade = useMemo(() => {
    const g = createBlade()
    paint(g, 0)
    return g
  }, [])
  const points = useMemo(() => createPoints(blade), [blade])
  const [view, setView] = useState({ name: 'Front' })
  const [spin, setSpin] = useState(true)
  const [dots, setDots] = useState(false)
  const [time, setTime] = useState(0)
  const [playing, setPlaying] = useState(false)
  const [source, setSource] = useState('mock')

  // Load the PINN predictions if the file exists; otherwise keep the mock data
  useEffect(() => {
    fetch('/predictions.json')
      .then((r) => (r.ok ? r.json() : Promise.reject()))
      .then((d) => { table = d; setSource('PINN') })
      .catch(() => {})
  }, [])

  // Repaint the blade whenever the time changes
  useEffect(() => { paint(blade, time) }, [blade, time, source])

  // Playback: 1 second of simulation per real second
  useEffect(() => {
    if (!playing) return
    const id = setInterval(() => setTime((t) => Math.min(t + 0.05, DURATION)), 50)
    return () => clearInterval(id)
  }, [playing])

  useEffect(() => { if (time >= DURATION) setPlaying(false) }, [time])

  const togglePlay = () => {
    if (!playing && time >= DURATION) setTime(0)
    setPlaying(!playing)
  }

  return (
    <div style={{ position: 'absolute', inset: 0, background: '#10151c',
      color: '#fff', fontFamily: 'Segoe UI, sans-serif' }}>
      <Canvas camera={{ position: [0, 0, 8], fov: 45 }}>
        <ambientLight intensity={0.8} />
        <directionalLight position={[5, 5, 5]} intensity={2} />
        <directionalLight position={[-5, 2, -5]} intensity={1} />
        <group position={[0, -1.2, 0]}>
          <mesh geometry={blade}>
            <meshStandardMaterial vertexColors metalness={0.2} roughness={0.5}
              side={THREE.DoubleSide} />
          </mesh>
          {dots && (
            <points geometry={points}>
              <pointsMaterial color="#ffffff" size={0.025} />
            </points>
          )}
          <Box y={-0.1} size={[1.6, 0.2, 0.9]} />
          <Box y={-0.3} size={[0.8, 0.2, 0.7]} />
          <Box y={-0.45} size={[1.1, 0.12, 0.7]} />
          <Box y={-0.58} size={[0.65, 0.14, 0.7]} />
          <Box y={-0.7} size={[0.9, 0.12, 0.7]} />
        </group>
        <Controls view={view} spin={spin} />
      </Canvas>

      <div style={{ position: 'absolute', top: 80, right: 20, padding: 16,
        border: '1px solid #56657a', borderRadius: 4, lineHeight: 1.9,
        background: 'rgba(16,21,28,0.85)' }}>
        <strong>Heat at t = {time.toFixed(1)} s</strong><br />
        Tip: {Math.round(temperature(1, time))} K<br />
        Middle: {Math.round(temperature(0.5, time))} K<br />
        Root: {Math.round(temperature(0, time))} K<br />
        <div style={{ marginTop: 8, height: 12, borderRadius: 3,
          background: 'linear-gradient(to right, hsl(238 100% 50%), hsl(178 100% 50%), hsl(119 100% 50%), hsl(59 100% 50%), hsl(0 100% 50%))' }} />
        <div style={{ display: 'flex', justifyContent: 'space-between',
          fontSize: 12 }}>
          <span>{T_COLD} K</span><span>{T_HOT} K</span>
        </div>
        <div style={{ fontSize: 11, opacity: 0.7 }}>{source === 'PINN' ? 'PINN predictions (cube model mapped to blade height)' : 'Mock data (PINN not connected yet)'}</div>
      </div>

      <div style={{ position: 'absolute', bottom: 20, left: 20, right: 20,
        display: 'flex', flexDirection: 'column', gap: 10 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          <button style={button} onClick={togglePlay}>
            {playing ? 'Pause' : time >= DURATION ? 'Replay' : 'Play'}
          </button>
          <input type="range" min="0" max={DURATION} step="0.05" value={time}
            onChange={(e) => { setPlaying(false); setTime(Number(e.target.value)) }}
            style={{ flex: 1, minWidth: 140 }} />
          <span style={{ minWidth: 90 }}>{time.toFixed(1)} / {DURATION} s</span>
        </div>
        <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
          {Object.keys(views).map((name) => (
            <button key={name} style={button} onClick={() => setView({ name })}>
              {name} view
            </button>
          ))}
          <button style={button} onClick={() => setSpin(!spin)}>
            {spin ? 'Stop rotation' : 'Start rotation'}
          </button>
          <button style={button} onClick={() => setDots(!dots)}>
            {dots ? 'Hide points' : 'Show points'}
          </button>
        </div>
      </div>
    </div>
  )
}