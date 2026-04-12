import React, { useState, useEffect } from 'react';
import { analyzeComplaint, getDemoComplaints, checkHealth } from '../utils/api';
import AnalysisResult from '../components/AnalysisResult';

const PRODUCTS = ['', 'Credit card', 'Personal loan', 'Checking account', 'Savings account', 'Mortgage', 'Student loan', 'Auto loan', 'Money transfer'];
const STATES = ['', 'AL','AK','AZ','AR','CA','CO','CT','DE','FL','GA','HI','ID','IL','IN','IA','KS','KY','LA','ME','MD','MA','MI','MN','MS','MO','MT','NE','NV','NH','NJ','NM','NY','NC','ND','OH','OK','OR','PA','RI','SC','SD','TN','TX','UT','VT','VA','WA','WV','WI','WY'];

export default function AnalyzePage() {
  const [narrative, setNarrative] = useState('');
  const [product, setProduct] = useState('');
  const [state, setState] = useState('');
  const [company, setCompany] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [demos, setDemos] = useState([]);
  const [health, setHealth] = useState(null);
  const [activeTab, setActiveTab] = useState('single');

  useEffect(() => {
    checkHealth().then(setHealth).catch(() => {});
    getDemoComplaints().then(d => setDemos(d.complaints || [])).catch(() => {});
  }, []);

  const handleSubmit = async () => {
    if (!narrative.trim() || narrative.length < 20) {
      setError('Please enter a complaint narrative (at least 20 characters).');
      return;
    }
    setError('');
    setLoading(true);
    setResult(null);
    try {
      const res = await analyzeComplaint({ narrative, product: product || undefined, state: state || undefined, company: company || undefined });
      setResult(res);
    } catch (e) {
      setError(e.response?.data?.detail || e.message || 'An error occurred. Is the backend running?');
    } finally {
      setLoading(false);
    }
  };

  const loadDemo = (demo) => {
    setNarrative(demo.narrative);
    setProduct(demo.product || '');
    setState(demo.state || '');
    setResult(null);
    setError('');
  };

  return (
    <div>
      <div style={{ marginBottom: '1.5rem' }}>
        <h1 style={{ fontSize: '1.6rem', fontWeight: 700, color: '#fff', marginBottom: '0.25rem' }}>
          ⚡ Complaint Analysis
        </h1>
        <p style={{ color: '#64748b', fontSize: '0.9rem' }}>
          Paste a complaint narrative to trigger the full agentic pipeline: classify → root cause → route → resolve
        </p>
      </div>

      {health && !health.api_key_configured && (
        <div className="alert alert-error" style={{ marginBottom: '1rem' }}>
          ⚠️ <strong>API Key not configured.</strong> Copy <code>backend/.env.example</code> to <code>backend/.env</code> and add your Anthropic API key.
        </div>
      )}

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1.6fr', gap: '1.5rem', alignItems: 'start' }}>
        {/* LEFT: Input Form */}
        <div>
          <div className="card">
            <div className="card-title">📝 Complaint Input</div>

            <div style={{ marginBottom: '1rem' }}>
              <label>Complaint Narrative *</label>
              <textarea
                rows={8}
                value={narrative}
                onChange={e => setNarrative(e.target.value)}
                placeholder="Paste the full complaint text here..."
              />
              <span style={{ fontSize: '0.75rem', color: '#64748b' }}>{narrative.length} characters</span>
            </div>

            <div className="grid-2" style={{ marginBottom: '1rem' }}>
              <div>
                <label>Product (optional)</label>
                <select value={product} onChange={e => setProduct(e.target.value)}>
                  {PRODUCTS.map(p => <option key={p} value={p}>{p || '— select —'}</option>)}
                </select>
              </div>
              <div>
                <label>State (optional)</label>
                <select value={state} onChange={e => setState(e.target.value)}>
                  {STATES.map(s => <option key={s} value={s}>{s || '— select —'}</option>)}
                </select>
              </div>
            </div>

            <div style={{ marginBottom: '1.25rem' }}>
              <label>Company Name (optional)</label>
              <input value={company} onChange={e => setCompany(e.target.value)} placeholder="e.g. Chase, Bank of America..." />
            </div>

            {error && <div className="alert alert-error">{error}</div>}

            <button className="btn btn-primary" onClick={handleSubmit} disabled={loading} style={{ width: '100%', padding: '0.8rem' }}>
              {loading ? <><span className="spinner" style={{ marginRight: '0.5rem' }} />Processing (30-60s)...</> : '🚀 Analyze Complaint'}
            </button>
          </div>

          {/* Demo Complaints */}
          <div className="card" style={{ marginTop: '1rem' }}>
            <div className="card-title">🎯 Demo Complaints</div>
            <p style={{ fontSize: '0.8rem', color: '#64748b', marginBottom: '0.75rem' }}>Click to load a sample CFPB-style complaint:</p>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
              {demos.map((d, i) => (
                <button
                  key={i}
                  className="btn btn-secondary"
                  onClick={() => loadDemo(d)}
                  style={{ textAlign: 'left', fontSize: '0.8rem', padding: '0.5rem 0.75rem' }}
                >
                  <span style={{ color: '#60a5fa', marginRight: '0.5rem' }}>{d.product}</span>
                  {d.narrative.substring(0, 60)}...
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* RIGHT: Result */}
        <div>
          {!result && !loading && (
            <div className="card" style={{ textAlign: 'center', padding: '3rem' }}>
              <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>🤖</div>
              <p style={{ color: '#64748b' }}>Your analysis will appear here.</p>
              <p style={{ color: '#475569', fontSize: '0.85rem', marginTop: '0.5rem' }}>The system runs 4 specialized AI agents in sequence.</p>
              <div style={{ marginTop: '1.5rem', display: 'flex', flexDirection: 'column', gap: '0.5rem', alignItems: 'center' }}>
                {['1. 🏷️ Classifier Agent', '2. 🔍 Root Cause Agent', '3. 📬 Routing Agent', '4. 🛠️ Resolution Agent'].map((s, i) => (
                  <div key={i} style={{ background: '#0f1117', padding: '0.4rem 1rem', borderRadius: 8, fontSize: '0.85rem', color: '#64748b' }}>{s}</div>
                ))}
              </div>
            </div>
          )}
          {loading && (
            <div className="card" style={{ textAlign: 'center', padding: '3rem' }}>
              <div style={{ fontSize: '2rem', marginBottom: '1rem' }}>⚙️</div>
              <div className="spinner" style={{ margin: '0 auto 1rem', width: '2rem', height: '2rem' }} />
              <p style={{ color: '#94a3b8' }}>Running agentic pipeline...</p>
              <p style={{ color: '#475569', fontSize: '0.8rem', marginTop: '0.5rem' }}>Classifier → Root Cause → Router → Resolution</p>
            </div>
          )}
          {result && <AnalysisResult result={result} />}
        </div>
      </div>
    </div>
  );
}
