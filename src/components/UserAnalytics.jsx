import React from 'react';
import { 
  BarChart, Bar, XAxis, YAxis, 
  Tooltip, ResponsiveContainer, Cell
} from 'recharts';
import { Clock, MousePointerClick, History } from 'lucide-react';

const UserAnalytics = ({ history, startTime, isInSidebar = false }) => {
  // Aggregate most used orbitals
  const usageMap = history.reduce((acc, interaction) => {
    const key = `${interaction.n}${interaction.l}${interaction.m >= 0 ? '+' : ''}${interaction.m}`;
    acc[key] = (acc[key] || 0) + 1;
    return acc;
  }, {});

  const usageData = Object.entries(usageMap)
    .map(([name, count]) => ({ name, count }))
    .sort((a, b) => b.count - a.count)
    .slice(0, 5);

  const duration = startTime ? Math.floor((Date.now() - startTime) / 1000) : 0;
  const minutes = Math.floor(duration / 60);
  const seconds = duration % 60;

  return (
    <div className={`user-analytics-container ${isInSidebar ? 'sidebar-mode' : ''}`}>
      <div className="sidebar-chart-section">
        <div className="sidebar-chart-label">
          <History size={14} className="text-blue-400" />
          <span>Popular Configs</span>
        </div>
        
        <div style={{ height: '160px', width: '100%', marginTop: '10px', minWidth: '300px' }}>
          <ResponsiveContainer width="100%" height="100%" minWidth={0}>
            <BarChart data={usageData} layout="vertical">
              <XAxis type="number" hide />
              <YAxis 
                dataKey="name" 
                type="category" 
                fontSize={9} 
                tick={{ fill: '#E0F7FA' }} 
                width={35}
              />
              <Tooltip 
                cursor={{ fill: 'transparent' }}
                contentStyle={{ background: '#0f1a25', border: '1px solid #00D9FF' }}
              />
              <Bar dataKey="count" radius={[0, 4, 4, 0]} isAnimationActive={false}>
                {usageData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={index === 0 ? '#00FFE0' : '#00D9FF'} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="stats-grid">
        <div className="stat-card">
          <Clock size={12} className="text-dim" />
          <div className="stat-content">
            <span className="stat-label">Time</span>
            <span className="stat-value">{minutes}:{seconds.toString().padStart(2, '0')}</span>
          </div>
        </div>
        <div className="stat-card">
          <MousePointerClick size={12} className="text-dim" />
          <div className="stat-content">
            <span className="stat-label">Actions</span>
            <span className="stat-value">{history.length}</span>
          </div>
        </div>
      </div>
    </div>
  );
};

export default UserAnalytics;
