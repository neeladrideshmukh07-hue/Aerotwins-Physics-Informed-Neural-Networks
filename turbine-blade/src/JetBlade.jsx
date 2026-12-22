import { useEffect, useMemo, useRef, useState } from 'react'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import * as THREE from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'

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

const views = { Front: [0, 0, 6], Side: [6, 0, 0], Top: [0, 6, 0.01] }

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
  const blade = useMemo(createBlade, [])
  const points = useMemo(() => createPoints(blade), [blade])
  const [view, setView] = useState({ name: 'Front' })
  const [spin, setSpin] = useState(true)
  const [dots, setDots] = useState(true)

  return (
    <div style={{ position: 'fixed', inset: 0, background: '#10151c',
      color: '#fff', fontFamily: 'Segoe UI, sans-serif' }}>
      <Canvas camera={{ position: [0, 0, 6], fov: 45 }}>
        <ambientLight intensity={0.8} />
        <directionalLight position={[5, 5, 5]} intensity={2} />
        <directionalLight position={[-5, 2, -5]} intensity={1} />
        <group position={[0, -1.2, 0]}>
          <mesh geometry={blade}><Metal /></mesh>
          {dots && (
            <points geometry={points}>
              <pointsMaterial color="#ffb020" size={0.025} />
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

      <h1 style={{ position: 'absolute', top: 0, left: 20, fontSize: 24,
        color: '#fff' }}>
        AeroTwin turbine blade
      </h1>

      <div style={{ position: 'absolute', bottom: 20, left: 20,
        display: 'flex', gap: 8, flexWrap: 'wrap' }}>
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
  )
}