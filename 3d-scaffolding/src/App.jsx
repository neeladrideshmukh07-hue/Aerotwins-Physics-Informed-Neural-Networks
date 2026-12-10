
import Scene3D from "./components/Scene3D";
import RotorControls from "./components/RotorControls";
import TurbineInfo from "./components/TurbineInfo";
import { RotorProvider } from "./components/RotorContext";
import "./App.css";

function App() {
  return (
    <RotorProvider>
      <div className="app">
        <header className="header">
          <h1>AEROTWIN</h1>
        </header>

        <main className="viewer">
          <Scene3D />
          <TurbineInfo />
        </main>

        <RotorControls />
      </div>
    </RotorProvider>
  );
}

export default App;
