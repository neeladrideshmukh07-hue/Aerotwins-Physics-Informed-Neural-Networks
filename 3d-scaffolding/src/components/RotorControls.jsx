
import { useRotor } from "./RotorContext";

export default function RotorControls() {
    const {
        isRunning,
        setIsRunning,
        speed,
        setSpeed,
        resetRotor,
    } = useRotor();

    const rpm = (speed * 60) / (2 * Math.PI);

    return (
        <div className="rotor-controls">
            <button
                className="control-button"
                onClick={() => setIsRunning(!isRunning)}
            >
                {isRunning ? "STOP" : "START"}
            </button>

            <button
                className="control-button"
                onClick={resetRotor}
            >
                RESET
            </button>

            <div className="speed-control">
                <label htmlFor="rotor-speed">
                    SPEED: {speed.toFixed(1)}x
                </label>

                <input
                    id="rotor-speed"
                    type="range"
                    min="0"
                    max="3"
                    step="0.1"
                    value={speed}
                    onChange={(event) =>
                        setSpeed(Number(event.target.value))
                    }
                />
            </div>

            <div className="rpm-display">
                <span className="rpm-label">ROTOR SPEED</span>
                <span className="rpm-value">
                    {isRunning ? rpm.toFixed(1) : "0.0"} RPM
                </span>
            </div>
        </div>
    );
}
