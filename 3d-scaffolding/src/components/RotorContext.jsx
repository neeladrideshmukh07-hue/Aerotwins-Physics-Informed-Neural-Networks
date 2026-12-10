
import {
    createContext,
    useContext,
    useState,
} from "react";

const RotorContext = createContext(null);

export function RotorProvider({ children }) {
    const [isRunning, setIsRunning] = useState(true);
    const [speed, setSpeed] = useState(0.7);
    const [resetKey, setResetKey] = useState(0);

    function resetRotor() {
        setIsRunning(false);
        setSpeed(0.7);
        setResetKey((previous) => previous + 1);
    }

    return (
        <RotorContext.Provider
            value={{
                isRunning,
                setIsRunning,
                speed,
                setSpeed,
                resetKey,
                resetRotor,
            }}
        >
            {children}
        </RotorContext.Provider>
    );
}

export function useRotor() {
    const context = useContext(RotorContext);

    if (!context) {
        throw new Error(
            "useRotor must be used inside RotorProvider"
        );
    }

    return context;
}
