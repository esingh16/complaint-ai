import React, { useState } from 'react';
import AnalyzePage from './pages/AnalyzePage';
import DashboardPage from './pages/DashboardPage';
import './App.css';

export default function App() {
  const [activePage, setActivePage] = useState('analyze');

  return (
    <div className="app">
      <nav className="navbar">
        <div className="nav-brand">
          <span className="nav-icon">🏦</span>
          <span className="nav-title">Complaint<span className="nav-accent">AI</span></span>
          <span className="nav-subtitle">Financial Services</span>
        </div>
        <div className="nav-links">
          <button
            className={`nav-btn ${activePage === 'analyze' ? 'active' : ''}`}
            onClick={() => setActivePage('analyze')}
          >
            ⚡ Analyze
          </button>
          <button
            className={`nav-btn ${activePage === 'dashboard' ? 'active' : ''}`}
            onClick={() => setActivePage('dashboard')}
          >
            📊 Dashboard
          </button>
        </div>
      </nav>
      <main className="main-content">
        {activePage === 'analyze' ? <AnalyzePage /> : <DashboardPage />}
      </main>
    </div>
  );
}
