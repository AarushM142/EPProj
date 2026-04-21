import React, { useState, useEffect, useCallback } from 'react';
import { Canvas } from '@react-three/fiber';
import { OrbitControls, PerspectiveCamera, Stars } from '@react-three/drei';
import { Atom, Info, Settings2, RefreshCcw, Zap } from 'lucide-react';
import OrbitalViewer from './components/OrbitalViewer';
import RightSidebar from './components/RightSidebar';

const API_URL = 'http://localhost:8000';

function App() {
  const [n, setN] = useState(2);
  const [l, setL] = useState(0);
  const [m, setM] = useState(0);
  const [data, setData] = useState(null);
  const [analyticsData, setAnalyticsData] = useState(null);
  const [startTime] = useState(Date.now());
  const [interactionHistory, setInteractionHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchOrbital = useCallback(async (currentN, currentL, currentM) => {
    setLoading(true);
    setError(null);
    try {
      const response = await fetch(`${API_URL}/orbital?n=${currentN}&l=${currentL}&m=${currentM}`);
      if (!response.ok) throw new Error('Backend error');
      const result = await response.json();
      setData(result);
      
      // Also fetch analytics
      const analyticsResp = await fetch(`${API_URL}/analytics?n=${currentN}&l=${currentL}`);
      if (analyticsResp.ok) {
        const analyticsResult = await analyticsResp.json();
        setAnalyticsData(analyticsResult);
      }
    } catch (err) {
      console.error(err);
      setError('Could not connect to Python backend. Ensure api.py is running.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchOrbital(n, l, m);
  }, [n, l, m, fetchOrbital]);

  // Debounced Interaction Tracking
  useEffect(() => {
    const timer = setTimeout(() => {
      setInteractionHistory(prev => [...prev, { n, l, m, timestamp: Date.now() }]);
    }, 800); // Wait for 800ms of inactivity to log interaction
    return () => clearTimeout(timer);
  }, [n, l, m]);

  const handleNChange = (val) => {
    const newN = parseInt(val);
    setN(newN);
    // Adjust l if it exceeds n-1
    if (l >= newN) {
      setL(newN - 1);
      // m will be adjusted by the l useEffect
    }
  };

  const handleLChange = (val) => {
    const newL = parseInt(val);
    setL(newL);
    if (Math.abs(m) > newL) {
      setM(0);
    }
  };

  const reset = () => {
    setN(2);
    setL(0);
    setM(0);
  };

  const orbitalSymbol = ['s', 'p', 'd', 'f', 'g'][l] || 'x';
  const orbitalName = `${n}${orbitalSymbol}`;
  const capacity = 2 * (2 * l + 1);

  return (
    <div className="dashboard-container">
      {/* 3D Visualization Area */}
      <div className="visualization-area">
        <div className={`loading-overlay ${loading ? 'active' : ''}`}>
          <div className="loading-spinner">
            <RefreshCcw className="animate-spin text-cyan-400" size={32} />
          </div>
        </div>

        {error && (
          <div className="absolute top-10 left-10 p-4 bg-red-900/40 border border-red-500 rounded-lg text-red-200 z-20 backdrop-blur-md">
            {error}
          </div>
        )}

        <Canvas>
          <PerspectiveCamera makeDefault position={[0, 0, 40]} />
          <OrbitControls enableDamping={true} dampingFactor={0.05} />
          <ambientLight intensity={0.5} />
          <pointLight position={[10, 10, 10]} />
          <Stars radius={100} depth={50} count={5000} factor={4} saturation={0} fade speed={1} />
          <OrbitalViewer data={data} />
        </Canvas>

        {/* Floating Controls Overlay (Quick Access) */}
        <div className="controls-footer">
          <div className="slider-group">
            <div className="slider-header">
              <div className="flex flex-col">
                <span className="slider-name">Principal No. (n)</span>
                <span className="slider-desc">Energy Level & Scale</span>
              </div>
              <span className="slider-val neon-pulse">{n}</span>
            </div>
            <input 
              type="range" min="1" max="5" value={n} 
              onChange={(e) => handleNChange(e.target.value)} 
            />
          </div>

          <div className="slider-group">
            <div className="slider-header">
              <div className="flex flex-col">
                <span className="slider-name">Azimuthal No. (l)</span>
                <span className="slider-desc">Shape & Momentum</span>
              </div>
              <span className="slider-val neon-pulse">{l}</span>
            </div>
            <input 
              type="range" min="0" max={n - 1} value={l} 
              onChange={(e) => handleLChange(e.target.value)} 
            />
          </div>

          <div className="slider-group">
            <div className="slider-header">
              <div className="flex flex-col">
                <span className="slider-name">Magnetic No. (m)</span>
                <span className="slider-desc">Spatial Orientation</span>
              </div>
              <span className="slider-val neon-pulse">{m}</span>
            </div>
            <input 
              type="range" min={-l} max={l} value={m} 
              onChange={(e) => setM(parseInt(e.target.value))} 
            />
          </div>

          <button onClick={reset} className="p-3 bg-cyan-500/10 border border-cyan-500/30 rounded-full text-cyan-400 hover:bg-cyan-500/20 transition-all">
            <RefreshCcw size={20} />
          </button>
        </div>
      </div>

      {/* New Unified Sidebar */}
      <RightSidebar 
        analyticsData={analyticsData}
        data={data}
        history={interactionHistory}
        startTime={startTime}
        orbitalName={orbitalName}
        capacity={capacity}
        nodes={{ radial: n-l-1, angular: l }}
        sym={l === 0 ? 'Spherical' : 'Axial'}
      />
    </div>
  );
}

export default App;
