
import { useEffect, useRef, useState } from "react";
import { Canvas } from "@react-three/fiber";
import {
    OrbitControls,
    Environment,
} from "@react-three/drei";

import TurbineBlade from "./TurbineBlade";

export default function Scene3D() {
    const controlsRef = useRef();

    const [showMeasurements, setShowMeasurements] = useState(false);
    const [selectedBlade, setSelectedBlade] = useState(null);

    // Detect mobile and tablet screen sizes
    const [isMobile, setIsMobile] = useState(
        () => window.matchMedia("(max-width: 800px)").matches
    );

    // Update layout detection when the screen is resized
    useEffect(() => {
        const mediaQuery = window.matchMedia("(max-width: 800px)");

        const handleScreenChange = (event) => {
            setIsMobile(event.matches);
        };

        setIsMobile(mediaQuery.matches);

        mediaQuery.addEventListener("change", handleScreenChange);

        return () => {
            mediaQuery.removeEventListener("change", handleScreenChange);
        };
    }, []);

    const initialCameraPosition = isMobile
        ? [0, 0, 8.5]
        : [4.5, 4, 6];

    const setCameraView = (view) => {
        const controls = controlsRef.current;

        if (!controls) return;

        const camera = controls.object;

        controls.target.set(0, 0, 0);
        camera.up.set(0, 1, 0);

        switch (view) {
            case "front":
                camera.position.set(0, 0, 8);
                break;

            case "side":
                camera.position.set(8, 0, 0);
                break;

            case "top":
                camera.position.set(0, 8, 0.001);
                camera.up.set(0, 0, -1);
                break;

            case "reset":
                if (isMobile) {
                    camera.position.set(0, 0, 8.5);
                } else {
                    camera.position.set(4.5, 4, 6);
                }
                break;

            default:
                break;
        }

        controls.update();
    };

    return (
        <div className="scene3d-container">

            {/* CAMERA AND MEASUREMENT CONTROLS */}

            <div className="scene-toolbar">

                <button
                    className="scene-button"
                    onClick={() => setCameraView("front")}
                >
                    FRONT VIEW
                </button>

                <button
                    className="scene-button"
                    onClick={() => setCameraView("side")}
                >
                    SIDE VIEW
                </button>

                <button
                    className="scene-button"
                    onClick={() => setCameraView("top")}
                >
                    TOP VIEW
                </button>

                <button
                    className="scene-button"
                    onClick={() => setCameraView("reset")}
                >
                    RESET VIEW
                </button>

                <button
                    className={`scene-button ${showMeasurements ? "active" : ""
                        }`}
                    onClick={() =>
                        setShowMeasurements((previous) => !previous)
                    }
                >
                    {showMeasurements
                        ? "HIDE MEASUREMENTS"
                        : "SHOW MEASUREMENTS"}
                </button>

            </div>

            {/* BLADE INSPECTION PANEL */}

            <div className="blade-inspection">

                <span className="blade-inspection-title">
                    BLADE INSPECTION
                </span>

                <div className="blade-selection-buttons">

                    {[1, 2, 3, 4, 5, 6].map((blade) => (
                        <button
                            key={blade}
                            className={`blade-selection-button ${selectedBlade === blade ? "selected" : ""
                                }`}
                            onClick={() => setSelectedBlade(blade)}
                        >
                            {blade}
                        </button>
                    ))}

                </div>

                <div className="blade-selected-info">

                    <span className="blade-selected-label">
                        SELECTED
                    </span>

                    <strong className="blade-selected-value">
                        {selectedBlade
                            ? `BLADE ${String(selectedBlade).padStart(2, "0")}`
                            : "NONE"}
                    </strong>

                </div>

                <button
                    className="scene-button blade-clear-button"
                    onClick={() => setSelectedBlade(null)}
                >
                    CLEAR SELECTION
                </button>

            </div>

            {/* 3D SCENE */}

            <Canvas
                key={isMobile ? "mobile-scene" : "desktop-scene"}
                camera={{
                    position: initialCameraPosition,
                    fov: isMobile ? 50 : 40,
                    near: 0.1,
                    far: 100,
                }}
                shadows
                dpr={[1, 2]}
                gl={{ antialias: true }}
            >

                <color attach="background" args={["#0F0F0F"]} />

                <ambientLight intensity={0.6} />

                <directionalLight
                    position={[5, 8, 6]}
                    intensity={2.2}
                    castShadow
                    shadow-mapSize-width={2048}
                    shadow-mapSize-height={2048}
                />

                <pointLight
                    position={[-5, 2, 4]}
                    intensity={1.2}
                    color="#FFFFFF"
                />

                <Environment preset="studio" />

                <TurbineBlade
                    showMeasurements={showMeasurements}
                    selectedBlade={selectedBlade}
                    onSelectBlade={setSelectedBlade}
                />

                <OrbitControls
                    ref={controlsRef}
                    makeDefault
                    enableDamping
                    dampingFactor={0.08}
                    enablePan={true}
                    enableZoom={true}
                    minDistance={3}
                    maxDistance={12}
                    autoRotate={false}
                />

            </Canvas>

        </div>
    );
}
