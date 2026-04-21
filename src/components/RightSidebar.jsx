import React, { useState } from 'react';
import { 
  AreaChart, Area, BarChart, Bar, XAxis, YAxis, 
  CartesianGrid, Tooltip, ResponsiveContainer 
} from 'recharts';
import { 
  ChevronLeft, ChevronRight, Binary, Users, Info, 
  Activity, Target, Layout, Zap, Settings2, Maximize2, X 
} from 'lucide-react';
import UserAnalytics from './UserAnalytics';

const RightSidebar = ({ analyticsData, data, history, startTime, orbitalName, capacity, nodes, sym }) => {
  const [collapsed, setCollapsed] = useState(false);
  const [activeTab, setActiveTab] = useState('info');
  const [expandedChart, setExpandedChart] = useState(null); // 'radial' | 'histogram' | 'user' | null

  // Compute histogram data for |psi|^2
  const histogramData = React.useMemo(() => {
    if (!data || !data.intensities) return [];
    const bins = Array(10).fill(0);
    data.intensities.forEach(val => {
      const b = Math.min(Math.floor(val * 10), 9);
      bins[b]++;
    });
    return bins.map((count, i) => ({
      range: `${(i * 10)}%`,
      count
    }));
  }, [data]);

  const acceptanceRatio = data?.total_sampled 
    ? ((data.count / data.total_sampled) * 100).toFixed(1) 
    : 0;

  return (
    <aside className={`right-sidebar ${collapsed ? 'collapsed' : ''} ${expandedChart ? 'full-width' : ''}`}>
      {/* Collapse Toggle (Hidden when fullscreen) */}
      {!expandedChart && (
        <button 
          className="sidebar-collapse-btn"
          onClick={() => setCollapsed(!collapsed)}
        >
          {collapsed ? <ChevronLeft size={16} /> : <ChevronRight size={16} />}
        </button>
      )}

      {!collapsed && (
        <div className="sidebar-content">
          {/* Tabs Navigation (Hidden when fullscreen) */}
          {!expandedChart && (
            <nav className="sidebar-tabs">
              <button 
                className={`sidebar-tab ${activeTab === 'info' ? 'active' : ''}`}
                onClick={() => setActiveTab('info')}
              >
                <Info size={16} /> <span>INFO</span>
              </button>
              <button 
                className={`sidebar-tab ${activeTab === 'scientific' ? 'active' : ''}`}
                onClick={() => setActiveTab('scientific')}
              >
                <Binary size={16} /> <span>PHYSICS</span>
              </button>
              <button 
                className={`sidebar-tab ${activeTab === 'user' ? 'active' : ''}`}
                onClick={() => setActiveTab('user')}
              >
                <Users size={16} /> <span>USER</span>
              </button>
            </nav>
          )}

          <div className="tab-viewport">
            {/* FULLSCREEN EXPANDED VIEW */}
            {expandedChart && (
              <div className="fullscreen-inner-view animate-fade-in">
                <button className="fullscreen-close-btn" onClick={() => setExpandedChart(null)}>
                  <X size={24} /> <span>Back to Simulator</span>
                </button>
                
                <div className="fullscreen-chart-container">
                  <div className="modal-header">
                    {expandedChart === 'radial' ? (
                      <>
                        <Activity className="text-cyan-400" size={32} />
                        <h2>RADIAL PROBABILITY DISTRIBUTION P(r)</h2>
                      </>
                    ) : (
                      <>
                        <Layout className="text-blue-400" size={32} />
                        <h2>PROBABILITY DENSITY HISTOGRAM (|&psi;|&sup2;)</h2>
                      </>
                    )}
                  </div>

                  <div className="modal-chart-viewport">
                    <ResponsiveContainer width="100%" height="100%">
                      {expandedChart === 'radial' ? (
                        <AreaChart data={analyticsData?.chartData} margin={{ top: 20, right: 30, left: 20, bottom: 40 }}>
                          <defs>
                            <linearGradient id="modalProb" x1="0" y1="0" x2="0" y2="1">
                              <stop offset="5%" stopColor="#00FFE0" stopOpacity={0.6}/>
                              <stop offset="95%" stopColor="#00FFE0" stopOpacity={0}/>
                            </linearGradient>
                          </defs>
                          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                          <XAxis dataKey="r" tick={{ fill: '#E0F7FA' }} label={{ value: 'Radius (a₀)', position: 'insideBottom', offset: -10, fill: '#00FFE0' }} />
                          <YAxis tick={{ fill: '#E0F7FA' }} />
                          <Tooltip contentStyle={{ background: '#050a12', border: '1px solid #00D9FF' }} />
                          <Area type="monotone" dataKey="probability" stroke="#00FFE0" strokeWidth={3} fill="url(#modalProb)" />
                        </AreaChart>
                      ) : (
                        <BarChart data={histogramData} margin={{ top: 20, right: 30, left: 20, bottom: 40 }}>
                          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                          <XAxis dataKey="range" tick={{ fill: '#E0F7FA' }} label={{ value: 'Density Threshold', position: 'insideBottom', offset: -10, fill: '#00D9FF' }} />
                          <YAxis tick={{ fill: '#E0F7FA' }} />
                          <Tooltip contentStyle={{ background: '#050a12', border: '1px solid #00D9FF' }} />
                          <Bar dataKey="count" fill="#00D9FF" radius={[8, 8, 0, 0]} />
                        </BarChart>
                      )}
                    </ResponsiveContainer>
                  </div>

                  <div className="modal-chart-info">
                    {expandedChart === 'radial' ? (
                      <div className="info-grid animate-fade-in">
                        <div className="info-block">
                          <h3>Physical Representation</h3>
                          <p>This graph plots the <b>Radial Probability Distribution</b> $P(r) = r^2|R{"_{nl}"}(r)|^2$. Unlike the wavefunction itself, this accounts for the spherical volume element, telling us where the electron is most likely to be found at a specific distance from the nucleus.</p>
                        </div>
                        <div className="info-block">
                          <h3>Scientific Significance</h3>
                          <p>The "humps" in the graph identify electronic shells. The points where the graph touches zero (excluding the origin) are <b>Radial Nodes</b>, which are physical spheres in space where the probability of finding an electron is zero.</p>
                        </div>
                      </div>
                    ) : (
                      <div className="info-grid animate-fade-in">
                        <div className="info-block">
                          <h3>Physical Representation</h3>
                          <p>The <b>Density Histogram</b> categorizes $|{"\psi"}|^2$ values across the sampled volume. It provides a statistical breakdown of the "brightness" levels seen in the 3D visualization.</p>
                        </div>
                        <div className="info-block">
                          <h3>Scientific Significance</h3>
                          <p>It characterizes the <b>Decay Profile</b> of the orbital. A high concentration in lower bins suggests a diffuse, large orbital, while a skewed distribution toward higher bins indicates localized, dense probability lobes near the nucleus.</p>
                        </div>
                      </div>
                    )}
                  </div>

                  <div className="modal-footer">
                    <div className="stat-card">
                      <span className="stat-label">Configuration</span>
                      <span className="stat-value">{orbitalName}</span>
                    </div>
                    <div className="stat-card">
                      <span className="stat-label">Sampled Points</span>
                      <span className="stat-value">{data?.count?.toLocaleString()}</span>
                    </div>
                    <div className="stat-card">
                      <span className="stat-label">Acceptance Ratio</span>
                      <span className="stat-value">{acceptanceRatio}%</span>
                    </div>
                  </div>
                </div>
              </div>
            )}

            {/* NORMAL TABS (Hidden when fullscreen) */}
            {!expandedChart && (
              <>
                {/* 1. INFO TAB */}
            {activeTab === 'info' && (
              <div className="tab-pane animate-fade-in">
                <div className="info-card">
                  <div className="flex items-center gap-2 mb-4">
                    <Zap className="text-cyan-400" size={16} />
                    <h3 className="m-0">Spectral Topology</h3>
                  </div>
                  <div className="property-row">
                    <span className="property-label">State Configuration</span>
                    <span className="property-value" style={{ fontSize: '1.2rem'}}>{orbitalName}</span>
                  </div>
                  <div className="property-row">
                    <span className="property-label">Degeneracy Limit</span>
                    <span className="property-value">{capacity} electrons</span>
                  </div>
                </div>

                <div className="info-card">
                  <div className="flex items-center gap-2 mb-4">
                    <Settings2 className="text-blue-400" size={16} />
                    <h3 className="m-0">Quantum Geometry</h3>
                  </div>
                  <div className="property-row">
                    <span className="property-label">Radial Nodes (n-l-1)</span>
                    <span className="property-value">{nodes.radial}</span>
                  </div>
                  <div className="property-row">
                    <span className="property-label">Angular Nodes (l)</span>
                    <span className="property-value">{nodes.angular}</span>
                  </div>
                  <div className="property-row">
                    <span className="property-label">Symmetry Group</span>
                    <span className="property-value">{sym}</span>
                  </div>
                </div>

                <div className="scientific-note">
                  <p>Probability density visualization is computed using a stochastic Monte Carlo solver for the non-relativistic Schrödinger equation.</p>
                </div>
              </div>
            )}

            {/* 2. SCIENTIFIC TAB */}
            {activeTab === 'scientific' && (
              <div className="tab-pane animate-fade-in">
                <div className="sidebar-chart-section group">
                  <div className="sidebar-chart-label">
                    <Activity size={14} className="text-cyan-400" />
                    <span>Radial Dist. P(r)</span>
                    <button 
                      className="chart-expand-btn"
                      onClick={() => setExpandedChart('radial')}
                    >
                      <Maximize2 size={12} />
                    </button>
                  </div>
                  <div style={{ height: '160px', width: '100%', marginTop: '10px', minWidth: '300px' }}>
                    <ResponsiveContainer width="100%" height="100%" minWidth={0}>
                      <AreaChart data={analyticsData?.chartData}>
                        <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" vertical={false} />
                        <XAxis dataKey="r" fontSize={8} tick={{ fill: '#64748B' }} />
                        <Tooltip contentStyle={{ background: '#0f1a25', border: '1px solid #00D9FF' }} />
                        <Area type="monotone" dataKey="probability" stroke="#00FFE0" fill="rgba(0, 255, 224, 0.2)" isAnimationActive={false} />
                      </AreaChart>
                    </ResponsiveContainer>
                  </div>
                  <p className="sidebar-chart-desc">
                    Defines the probability of finding an electron at distance <i>r</i>. Peaks represent shell maxima; zeros represent radial nodes.
                  </p>
                </div>

                <div className="sidebar-chart-section group">
                  <div className="sidebar-chart-label">
                    <Layout size={14} className="text-blue-400" />
                    <span>Density Histogram</span>
                    <button 
                      className="chart-expand-btn"
                      onClick={() => setExpandedChart('histogram')}
                    >
                      <Maximize2 size={12} />
                    </button>
                  </div>
                  <div style={{ height: '160px', width: '100%', marginTop: '10px', minWidth: '300px' }}>
                    <ResponsiveContainer width="100%" height="100%" minWidth={0}>
                      <BarChart data={histogramData}>
                        <XAxis dataKey="range" fontSize={8} tick={{ fill: '#64748B' }} />
                        <Tooltip contentStyle={{ background: '#0f1a25', border: '1px solid #00D9FF' }} />
                        <Bar dataKey="count" fill="#00D9FF" radius={[2, 2, 0, 0]} isAnimationActive={false} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                  <p className="sidebar-chart-desc">
                    Visualizes cloud concentration. High bins signify dense inner lobes; low bins map to the diffuse "fuzzy" edges of the state.
                  </p>
                </div>

                <div className="info-card" style={{ marginTop: 'auto' }}>
                  <div className="property-row">
                    <span className="property-label">Sampling Ratio</span>
                    <span className="property-value" style={{ color: '#00D9FF' }}>{acceptanceRatio}%</span>
                  </div>
                  <div className="property-row">
                    <span className="property-label">Peak Radius</span>
                    <span className="property-value">{analyticsData?.peakR.toFixed(2)} a₀</span>
                  </div>
                </div>
              </div>
            )}

            {/* 3. USER TAB */}
            {activeTab === 'user' && (
              <div className="tab-pane animate-fade-in">
                <UserAnalytics history={history} startTime={startTime} isInSidebar={true} />
              </div>
            )}
          </>
        )}
      </div>
    </div>
  )}
    </aside>
  );
};

export default RightSidebar;
