import React, { useState, useEffect } from 'react';
import { getMetrics, getRecentComplaints } from '../utils/api';
import {
  PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, Tooltip,
  ResponsiveContainer, Legend
} from 'recharts';

const COLORS = {
  critical: '#f87171', high: '#fb923c', medium: '#fbbf24', low: '#4ade80',
  severe: '#f87171', moderate: '#fbbf24', minimal: '#4ade80',
  blue: ['#3b82f6','#60a5fa','#93c5fd','#bfdbfe','#dbeafe','#1d4ed8','#1e40af','#1e3a8a','#172554'],
};

const CustomTooltip = ({ active, payload, label }) => {
  if (active && payload && payload.length) {
    return (
      <div style={{ background: '#1e2d40', border: '1px solid #2d3f55', borderRadius: 8, padding: '0.6rem 1rem', fontSize: '0.85rem' }}>
        <p style={{ color: '#94a3b8' }}>{label || payload[0].name}</p>
        <p style={{ color: '#60a5fa', fontWeight: 700 }}>{payload[0].value}</p>
      </div>
    );
  }
  return null;
};

function StatCard({ label, value, icon, color = '#60a5fa', sub }) {
  return (
    <div className="card" style={{ textAlign: 'center' }}>
      <div style={{ fontSize: '1.8rem', marginBottom: '0.25rem' }}>{icon}</div>
      <div style={{ fontSize: '1.8rem', fontWeight: 800, color }}>{value}</div>
      <div style={{ color: '#64748b', fontSize: '0.8rem', marginTop: '0.25rem' }}>{label}</div>
      {sub && <div style={{ color: '#475569', fontSize: '0.75rem', marginTop: '0.15rem' }}>{sub}</div>}
    </div>
  );
}

const priorityLabel = (p) => ({ 1: 'P1-Critical', 2: 'P2-High', 3: 'P3-Medium', 4: 'P4-Low', 5: 'P5-Routine' }[p] || `P${p}`);
const severityBadge = (s) => ({ critical: 'badge-critical', high: 'badge-high', medium: 'badge-medium', low: 'badge-low' }[s] || '');
const riskBadge = (r) => ({ severe: 'badge-critical', high: 'badge-high', moderate: 'badge-medium', low: 'badge-low', minimal: 'badge-minimal' }[r] || '');

export default function DashboardPage() {
  const [metrics, setMetrics] = useState(null);
  const [recent, setRecent] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const fetchData = async () => {
    setLoading(true);
    try {
      const [m, r] = await Promise.all([getMetrics(), getRecentComplaints(10)]);
      setMetrics(m);
      setRecent(r.recent || []);
    } catch (e) {
      setError('Could not load metrics. Make sure the backend is running.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchData(); }, []);

  if (loading) return (
    <div style={{ textAlign: 'center', padding: '4rem' }}>
      <div className="spinner" style={{ margin: '0 auto 1rem', width: '2.5rem', height: '2.5rem' }} />
      <p style={{ color: '#64748b' }}>Loading metrics...</p>
    </div>
  );

  if (error) return <div className="alert alert-error">{error}</div>;

  if (!metrics || metrics.total_processed === 0) return (
    <div style={{ textAlign: 'center', padding: '4rem' }}>
      <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>📊</div>
      <h2 style={{ color: '#94a3b8', marginBottom: '0.5rem' }}>No data yet</h2>
      <p style={{ color: '#64748b' }}>Process some complaints on the Analyze page to see metrics here.</p>
    </div>
  );

  // Prepare chart data
  const severityData = Object.entries(metrics.severity_distribution || {}).map(([name, value]) => ({ name, value }));
  const riskData = Object.entries(metrics.compliance_risk_distribution || {}).map(([name, value]) => ({ name, value }));
  const teamData = Object.entries(metrics.team_routing_distribution || {})
    .sort((a, b) => b[1] - a[1])
    .map(([name, value]) => ({ name: name.replace(' ', '\n'), value }));

  const severityColors = severityData.map(d => COLORS[d.name] || '#60a5fa');
  const riskColors = riskData.map(d => COLORS[d.name] || '#60a5fa');

  return (
    <div>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1.5rem' }}>
        <div>
          <h1 style={{ fontSize: '1.6rem', fontWeight: 700, color: '#fff', marginBottom: '0.25rem' }}>📊 Dashboard</h1>
          <p style={{ color: '#64748b', fontSize: '0.9rem' }}>Real-time metrics across all processed complaints</p>
        </div>
        <button className="btn btn-secondary" onClick={fetchData}>🔄 Refresh</button>
      </div>

      {/* Stat Cards */}
      <div className="grid-4" style={{ marginBottom: '1.5rem' }}>
        <StatCard label="Total Processed" value={metrics.total_processed} icon="📋" color="#60a5fa" />
        <StatCard label="Avg Processing Time" value={`${(metrics.avg_processing_time_ms / 1000).toFixed(1)}s`} icon="⚡" color="#a78bfa" />
        <StatCard label="Escalation Rate" value={`${(metrics.escalation_rate * 100).toFixed(0)}%`} icon="⚠️" color="#fb923c" />
        <StatCard label="Systemic Issues" value={metrics.systemic_issues_detected || 0} icon="🔍" color="#f87171" sub="requiring pattern review" />
      </div>

      <div style={{ marginBottom: '1.5rem' }}>
        <div className="grid-2" style={{ marginBottom: '1rem' }}>
          {/* Severity Distribution */}
          <div className="card">
            <div className="card-title">🎯 Severity Distribution</div>
            <ResponsiveContainer width="100%" height={220}>
              <PieChart>
                <Pie data={severityData} cx="50%" cy="50%" innerRadius={55} outerRadius={90} paddingAngle={3} dataKey="value">
                  {severityData.map((entry, i) => <Cell key={i} fill={severityColors[i]} />)}
                </Pie>
                <Tooltip content={<CustomTooltip />} />
                <Legend formatter={(v) => <span style={{ color: '#94a3b8', fontSize: '0.8rem' }}>{v}</span>} />
              </PieChart>
            </ResponsiveContainer>
          </div>

          {/* Compliance Risk */}
          <div className="card">
            <div className="card-title">⚖️ Compliance Risk Distribution</div>
            <ResponsiveContainer width="100%" height={220}>
              <PieChart>
                <Pie data={riskData} cx="50%" cy="50%" innerRadius={55} outerRadius={90} paddingAngle={3} dataKey="value">
                  {riskData.map((entry, i) => <Cell key={i} fill={riskColors[i]} />)}
                </Pie>
                <Tooltip content={<CustomTooltip />} />
                <Legend formatter={(v) => <span style={{ color: '#94a3b8', fontSize: '0.8rem' }}>{v}</span>} />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Team Routing */}
        <div className="card" style={{ marginBottom: '1rem' }}>
          <div className="card-title">🏢 Team Routing Distribution</div>
          <ResponsiveContainer width="100%" height={220}>
            <BarChart data={teamData} margin={{ top: 5, right: 20, left: 0, bottom: 60 }}>
              <XAxis dataKey="name" tick={{ fill: '#64748b', fontSize: 11 }} angle={-30} textAnchor="end" interval={0} />
              <YAxis tick={{ fill: '#64748b', fontSize: 11 }} allowDecimals={false} />
              <Tooltip content={<CustomTooltip />} />
              <Bar dataKey="value" fill="#3b82f6" radius={[4, 4, 0, 0]}>
                {teamData.map((_, i) => <Cell key={i} fill={COLORS.blue[i % COLORS.blue.length]} />)}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Top Issues */}
        <div className="card" style={{ marginBottom: '1rem' }}>
          <div className="card-title">🔥 Top Issues</div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
            {(metrics.top_issues || []).map((item, i) => (
              <div key={i} style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                <span style={{ color: '#3b82f6', fontWeight: 700, minWidth: 20, fontSize: '0.9rem' }}>{i + 1}</span>
                <div style={{ flex: 1 }}>
                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '0.2rem' }}>
                    <span style={{ fontSize: '0.85rem', color: '#e2e8f0' }}>{item.issue}</span>
                    <span style={{ fontSize: '0.8rem', color: '#64748b' }}>{item.count}</span>
                  </div>
                  <div style={{ height: 4, background: '#1e2d40', borderRadius: 2 }}>
                    <div style={{ height: '100%', background: '#3b82f6', borderRadius: 2, width: `${(item.count / metrics.total_processed) * 100}%` }} />
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Recent Complaints Table */}
      {recent.length > 0 && (
        <div className="card">
          <div className="card-title">🕐 Recent Complaints</div>
          <div style={{ overflowX: 'auto' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.82rem' }}>
              <thead>
                <tr style={{ borderBottom: '1px solid #1e2d40' }}>
                  {['ID', 'Product', 'Issue', 'Severity', 'Risk', 'Team', 'Priority', 'SLA', 'Time'].map(h => (
                    <th key={h} style={{ padding: '0.5rem 0.75rem', textAlign: 'left', color: '#64748b', fontWeight: 600 }}>{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {recent.map((r, i) => (
                  <tr key={i} style={{ borderBottom: '1px solid #0f1117' }}>
                    <td style={{ padding: '0.5rem 0.75rem', color: '#60a5fa', fontWeight: 600 }}>{r.complaint_id}</td>
                    <td style={{ padding: '0.5rem 0.75rem', color: '#e2e8f0' }}>{r.product}</td>
                    <td style={{ padding: '0.5rem 0.75rem', color: '#94a3b8', maxWidth: 180, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{r.issue}</td>
                    <td style={{ padding: '0.5rem 0.75rem' }}><span className={`badge ${severityBadge(r.severity)}`}>{r.severity}</span></td>
                    <td style={{ padding: '0.5rem 0.75rem' }}><span className={`badge ${riskBadge(r.compliance_risk)}`}>{r.compliance_risk}</span></td>
                    <td style={{ padding: '0.5rem 0.75rem', color: '#94a3b8' }}>{r.primary_team}</td>
                    <td style={{ padding: '0.5rem 0.75rem', color: '#e2e8f0' }}>P{r.priority_level}</td>
                    <td style={{ padding: '0.5rem 0.75rem', color: '#94a3b8' }}>{r.sla_hours}h</td>
                    <td style={{ padding: '0.5rem 0.75rem', color: '#475569' }}>{r.processing_time_ms.toFixed(0)}ms</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
