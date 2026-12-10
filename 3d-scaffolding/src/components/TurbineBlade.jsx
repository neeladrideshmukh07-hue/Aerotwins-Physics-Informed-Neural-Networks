
import { useMemo, useRef, useEffect } from "react";
import * as THREE from "three";
import { useFrame } from "@react-three/fiber";
import { Html, Line, Edges } from "@react-three/drei";
import { useRotor } from "./RotorContext";

function createBladeGeometry() {
    const geometry = new THREE.BufferGeometry();

    const radialSegments = 40;
    const chordSegments = 16;
    const vertices = [];
    const indices = [];

    const bladeLength = 2.45;
    const rootRadius = 0.30;

    for (let side = 0; side < 2; side++) {
        for (let i = 0; i <= radialSegments; i++) {
            const t = i / radialSegments;
            const radius = rootRadius + t * bladeLength;
            const chord = 0.48 * (1 - 0.48 * t) + 0.06;
            const sweep = 0.30 * t * t;

            const twist = THREE.MathUtils.degToRad(22 - 32 * t);

            const thickness =
                0.055 * Math.sin(Math.PI * t) + 0.018;

            for (let j = 0; j <= chordSegments; j++) {
                const v = j / chordSegments - 0.5;
                const localChord = v * chord;

                const z =
                    sweep + localChord * Math.cos(twist);

                const y =
                    -localChord * Math.sin(twist) +
                    (side === 0 ? thickness : -thickness);

                vertices.push(radius, y, z);
            }
        }
    }

    const surfaceSize =
        (radialSegments + 1) * (chordSegments + 1);

    for (let side = 0; side < 2; side++) {
        const offset = side * surfaceSize;

        for (let i = 0; i < radialSegments; i++) {
            for (let j = 0; j < chordSegments; j++) {
                const a =
                    offset + i * (chordSegments + 1) + j;

                const b = a + chordSegments + 1;
                const c = b + 1;
                const d = a + 1;

                if (side === 0) {
                    indices.push(a, b, d, b, c, d);
                } else {
                    indices.push(a, d, b, b, d, c);
                }
            }
        }
    }

    const edgePairs = [
        [0, chordSegments],
        [
            radialSegments * (chordSegments + 1),
            radialSegments * (chordSegments + 1) + chordSegments
        ],
    ];

    for (const [start] of edgePairs) {
        for (let j = 0; j < chordSegments; j++) {
            const a = start + j;
            const b = a + 1;
            const c = surfaceSize + b;
            const d = surfaceSize + a;

            indices.push(a, b, d, b, c, d);
        }
    }

    for (const j of [0, chordSegments]) {
        for (let i = 0; i < radialSegments; i++) {
            const a = i * (chordSegments + 1) + j;
            const b = a + chordSegments + 1;
            const c = surfaceSize + b;
            const d = surfaceSize + a;

            indices.push(a, b, d, b, c, d);
        }
    }

    geometry.setAttribute(
        "position",
        new THREE.Float32BufferAttribute(vertices, 3)
    );

    geometry.setIndex(indices);
    geometry.computeVertexNormals();

    return geometry;
}

function MeasurementLabel({ children, position }) {
    return (
        <Html
            position={position}
            center
            distanceFactor={8}
            style={{
                color: "#FFFFFF",
                background: "#0F0F0F",
                border: "1px solid #8A8A8A",
                padding: "6px 9px",
                fontSize: "11px",
                fontWeight: "600",
                letterSpacing: "1px",
                whiteSpace: "nowrap",
                pointerEvents: "none"
            }}
        >
            {children}
        </Html>
    );
}

function TurbineMeasurements() {
    return (
        <group>
            <Line
                points={[
                    [-2.75, 0.04, -3.05],
                    [2.75, 0.04, -3.05]
                ]}
                color="#FFFFFF"
                lineWidth={2}
            />

            <Line
                points={[
                    [-2.75, 0.04, -3.20],
                    [-2.75, 0.04, -2.90]
                ]}
                color="#E0E0E0"
                lineWidth={2}
            />

            <Line
                points={[
                    [2.75, 0.04, -3.20],
                    [2.75, 0.04, -2.90]
                ]}
                color="#E0E0E0"
                lineWidth={2}
            />

            <MeasurementLabel position={[0, 0.12, -3.35]}>
                ROTOR DIA: 5.50 UNITS
            </MeasurementLabel>

            <Line
                points={[
                    [0.30, 0.05, 3.05],
                    [2.75, 0.05, 3.05]
                ]}
                color="#E0E0E0"
                lineWidth={2}
            />

            <Line
                points={[
                    [0.30, 0.05, 2.90],
                    [0.30, 0.05, 3.20]
                ]}
                color="#E0E0E0"
                lineWidth={2}
            />

            <Line
                points={[
                    [2.75, 0.05, 2.90],
                    [2.75, 0.05, 3.20]
                ]}
                color="#E0E0E0"
                lineWidth={2}
            />

            <MeasurementLabel position={[1.525, 0.13, 3.30]}>
                BLADE: 2.45 UNITS
            </MeasurementLabel>
        </group>
    );
}

export default function TurbineBlade({
    showMeasurements = false,
    selectedBlade = null,
    onSelectBlade
}) {
    const rotorRef = useRef();

    const { isRunning, speed, resetKey } = useRotor();

    useEffect(() => {
        if (rotorRef.current) {
            rotorRef.current.rotation.y = 0;
        }
    }, [resetKey]);

    useFrame((_, delta) => {
        if (rotorRef.current && isRunning) {
            rotorRef.current.rotation.y += delta * speed;
        }
    });

    const bladeGeometry = useMemo(
        () => createBladeGeometry(),
        []
    );

    const bladeCount = 6;

    return (
        <>
            <group ref={rotorRef}>

                {/* CENTRAL HUB */}
                <mesh castShadow receiveShadow>
                    <cylinderGeometry args={[0.43, 0.43, 0.48, 64]} />
                    <meshStandardMaterial
                        color="#333333"
                        metalness={0.85}
                        roughness={0.28}
                    />
                </mesh>

                {/* FRONT HUB CAP */}
                <mesh position={[0, 0.26, 0]} castShadow>
                    <cylinderGeometry args={[0.25, 0.25, 0.12, 64]} />
                    <meshStandardMaterial
                        color="#8A8A8A"
                        metalness={0.9}
                        roughness={0.22}
                    />
                </mesh>

                {/* REAR HUB CAP */}
                <mesh position={[0, -0.26, 0]} castShadow>
                    <cylinderGeometry args={[0.25, 0.25, 0.12, 64]} />
                    <meshStandardMaterial
                        color="#8A8A8A"
                        metalness={0.9}
                        roughness={0.22}
                    />
                </mesh>

                {/* SELECTABLE BLADES */}
                {Array.from({ length: bladeCount }).map((_, index) => {
                    const bladeNumber = index + 1;

                    const isSelected =
                        selectedBlade === bladeNumber;

                    const isAnySelected =
                        selectedBlade !== null;

                    const angle =
                        (index / bladeCount) * Math.PI * 2;

                    return (
                        <group
                            key={index}
                            rotation={[0, angle, 0]}
                        >
                            <mesh
                                geometry={bladeGeometry}
                                castShadow
                                receiveShadow
                                onClick={(event) => {
                                    event.stopPropagation();
                                    onSelectBlade?.(bladeNumber);
                                }}
                            >
                                <meshStandardMaterial
                                    color={
                                        isSelected
                                            ? "#FFFFFF"
                                            : isAnySelected
                                                ? "#555555"
                                                : "#E0E0E0"
                                    }
                                    emissive={
                                        isSelected
                                            ? "#FFFFFF"
                                            : "#000000"
                                    }
                                    emissiveIntensity={
                                        isSelected ? 1.2 : 0
                                    }
                                    metalness={0.5}
                                    roughness={0.3}
                                    side={THREE.DoubleSide}
                                />

                                {isSelected && (
                                    <Edges
                                        threshold={15}
                                        color="#FFFFFF"
                                        lineWidth={2}
                                    />
                                )}
                            </mesh>
                        </group>
                    );
                })}
            </group>

            {showMeasurements && (
                <TurbineMeasurements />
            )}
        </>
    );
}
