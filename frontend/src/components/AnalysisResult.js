import React, { useState } from 'react';

const severityColor = (s) => {
  const map = { critical: 'badge-critical', high: 'badge-high', medium: 'badge-medium', low: 'badge-low' };
  return map[s] || 'badge-low';
};

const riskColor = (r) => {
  const map = { severe: 'badge-critical', high: 'badge-high', moderate: 'badge-medium', low: 'badge-low', minimal: 'badge-minimal' };
  return map[r] || 'badge-minimal';
};

const priorityLabel = (p) => {
  const map = { 1: '🔴 P1', 2: '🟠 P2', 3: '🟡 P3', 4: '🟢 P4', 5: '⚪ P5' };
  return map[p] || p;
};

function Section({ title, icon, children, defaultOpen = true }) {
  const [open, setOpen] = useState(defaultOpen);
  return (
    <div className="card" style={{ marginBottom: '1rem' }}>
      <button
        onClick={() => setOpen(!open)}
        style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', background: 'none', border: 'none', color: '#94a3b8', cursor: 'pointer', width: '100%', textAlign: 'left', padding: 0 }}
      >
        <span style={{ fontSize: '1.1rem' }}>{icon}</span>
        <span style={{ fontWeight: 600, fontSize: '1rem', color: '#e2e8f0' }}>{title}</span>
        <span style={{ marginLeft: 'auto', fontSize: '0.8rem' }}>{open ? '▲' : '▼'}</span>
      </button>
      {open && <div style={{ marginTop: '1rem' }}>{children}</div>}
    </div>
  );
}

function Row({ label, value, badge }) {
  return (
    <div style={{ display: 'flex', gap: '1rem', padding: '0.4rem 0', borderBottom: '1px solid #1e2d40', alignItems: 'flex-start' }}>
      <span style={{ color: '#64748b', fontSize: '0.85rem', minWidth: 160 }}>{label}</span>
      {badge
        ? <span className={`badge ${badge}`}>{value}</span>
        : <span style={{ color: '#e2e8f0', fontSize: '0.9rem' }}>{value}</span>
      }
    </div>
  );
}

export default function AnalysisResult({ result }) {
  if (!result) return null;
  const { classification, root_cause, routing, resolution, processing_time_ms, complaint_id } = result;

  return (
    <div style={{ marginTop: '1.5rem' }}>
      {/* Header bar */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: '1rem', flexWrap: 'wrap' }}>
        <span style={{ fontSize: '1.2rem', fontWeight: 700, color: '#60a5fa' }}>#{complaint_id}</span>
        <span className={`badge ${severityColor(classification.severity)}`}>{classification.severity} severity</span>
        <span className={`badge ${riskColor(classification.compliance_risk)}`}>{classification.compliance_risk} compliance risk</span>
        {routing.escalation_required && <span className="badge badge-critical">⚠ Escalation Required</span>}
        <span style={{ marginLeft: 'auto', color: '#64748b', fontSize: '0.8rem' }}>⏱ {processing_time_ms.toFixed(0)}ms</span>
      </div>

      {/* Classification */}
      <Section title="Classification" icon="🏷️">
        <Row label="Product" value={classification.product + (classification.sub_product ? ` › ${classification.sub_product}` : '')} />
        <Row label="Issue" value={classification.issue + (classification.sub_issue ? ` › ${classification.sub_issue}` : '')} />
        <Row label="Severity" value={classification.severity} badge={severityColor(classification.severity)} />
        <Row label="Compliance Risk" value={classification.compliance_risk} badge={riskColor(classification.compliance_risk)} />
        <Row label="Confidence" value={`${(classification.confidence * 100).toFixed(0)}%`} />
        <div style={{ marginTop: '0.75rem', padding: '0.75rem', background: '#0f1117', borderRadius: 8, fontSize: '0.85rem', color: '#94a3b8' }}>
          💬 {classification.reasoning}
        </div>
      </Section>

      {/* Root Cause */}
      <Section title="Root Cause Analysis" icon="🔍">
        <Row label="Primary Cause" value={root_cause.primary_cause} />
        <Row label="Systemic Issue" value={root_cause.systemic_issue ? '⚠️ Yes — may affect multiple customers' : '✓ No — isolated incident'} />
        {root_cause.contributing_factors.length > 0 && (
          <div style={{ padding: '0.6rem 0' }}>
            <span style={{ color: '#64748b', fontSize: '0.85rem', display: 'block', marginBottom: '0.4rem' }}>Contributing Factors</span>
            <div className="tag-list">{root_cause.contributing_factors.map((f, i) => <span key={i} className="tag">{f}</span>)}</div>
          </div>
        )}
        {root_cause.pattern_indicators.length > 0 && (
          <div style={{ padding: '0.6rem 0' }}>
            <span style={{ color: '#64748b', fontSize: '0.85rem', display: 'block', marginBottom: '0.4rem' }}>Pattern Indicators</span>
            <div className="tag-list">{root_cause.pattern_indicators.map((p, i) => <span key={i} className="tag" style={{ borderColor: '#7c2d12', color: '#fb923c' }}>{p}</span>)}</div>
          </div>
        )}
        <div style={{ marginTop: '0.5rem', padding: '0.75rem', background: '#0f1117', borderRadius: 8, fontSize: '0.85rem', color: '#94a3b8' }}>
          💬 {root_cause.reasoning}
        </div>
      </Section>

      {/* Routing */}
      <Section title="Team Routing" icon="📬">
        <Row label="Primary Team" value={`🏢 ${routing.primary_team}`} />
        <Row label="Priority" value={priorityLabel(routing.priority_level)} />
        <Row label="SLA" value={`${routing.sla_hours} hours`} />
        {routing.escalation_required && <Row label="Escalation Reason" value={routing.escalation_reason || '—'} />}
        {routing.secondary_teams.length > 0 && (
          <div style={{ padding: '0.6rem 0' }}>
            <span style={{ color: '#64748b', fontSize: '0.85rem', display: 'block', marginBottom: '0.4rem' }}>CC: Teams</span>
            <div className="tag-list">{routing.secondary_teams.map((t, i) => <span key={i} className="tag">{t}</span>)}</div>
          </div>
        )}
        <div style={{ marginTop: '0.5rem', padding: '0.75rem', background: '#0f1117', borderRadius: 8, fontSize: '0.85rem', color: '#94a3b8' }}>
          💬 {routing.reasoning}
        </div>
      </Section>

      {/* Resolution Plan */}
      <Section title="Resolution Plan" icon="🛠️">
        <div className="grid-2" style={{ gap: '1.5rem' }}>
          <div>
            <p style={{ fontSize: '0.85rem', color: '#64748b', marginBottom: '0.5rem' }}>Immediate Steps (24h)</p>
            <ol className="step-list">{resolution.immediate_steps.map((s, i) => <li key={i}>{s}</li>)}</ol>
          </div>
          <div>
            <p style={{ fontSize: '0.85rem', color: '#64748b', marginBottom: '0.5rem' }}>Remediation Steps</p>
            <ol className="step-list">{resolution.remediation_steps.map((s, i) => <li key={i}>{s}</li>)}</ol>
          </div>
        </div>
        <div className="divider" />
        <p style={{ fontSize: '0.85rem', color: '#64748b', marginBottom: '0.5rem' }}>📧 Customer Response (Regulatory-Compliant)</p>
        <div style={{ background: '#0f1117', borderRadius: 8, padding: '1rem', fontSize: '0.85rem', color: '#cbd5e1', whiteSpace: 'pre-wrap', fontFamily: 'monospace', lineHeight: 1.7 }}>
          {resolution.customer_response}
        </div>
        {resolution.regulatory_notes && (
          <>
            <div className="divider" />
            <div className="alert alert-info">
              <strong>⚖️ Regulatory Notes:</strong> {resolution.regulatory_notes}
            </div>
          </>
        )}
        <div className="divider" />
        <p style={{ fontSize: '0.85rem', color: '#64748b', marginBottom: '0.5rem' }}>Preventive Recommendations</p>
        <div className="tag-list">{resolution.preventive_recommendations.map((r, i) => <span key={i} className="tag" style={{ color: '#4ade80', borderColor: '#14532d' }}>{r}</span>)}</div>
        <p style={{ marginTop: '0.75rem', fontSize: '0.85rem', color: '#64748b' }}>
          ⏰ Estimated resolution: <strong style={{ color: '#e2e8f0' }}>{resolution.estimated_resolution_days} business days</strong>
        </p>
      </Section>
    </div>
  );
}
