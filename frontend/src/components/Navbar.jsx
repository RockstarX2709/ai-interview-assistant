import React, { useState } from 'react';
import { Brain, Settings, LogOut, Key, Check, AlertCircle } from 'lucide-react';

export default function Navbar({ user, onLogout, settings, setSettings }) {
  const [showSettings, setShowSettings] = useState(false);
  const [geminiKey, setGeminiKey] = useState(settings.geminiKey || '');
  const [openaiKey, setOpenaiKey] = useState(settings.openaiKey || '');
  const [saveStatus, setSaveStatus] = useState(false);

  const handleSaveKeys = (e) => {
    e.preventDefault();
    const newSettings = { geminiKey, openaiKey };
    setSettings(newSettings);
    localStorage.setItem('user_api_settings', JSON.stringify(newSettings));
    setSaveStatus(true);
    setTimeout(() => setSaveStatus(false), 2000);
  };

  return (
    <nav className="glass-panel" style={{
      margin: '16px 24px',
      padding: '12px 24px',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'space-between',
      position: 'relative',
      zIndex: 100,
      borderRadius: '12px'
    }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
        <div style={{
          background: 'linear-gradient(135deg, var(--accent-cyan), var(--accent-blue))',
          padding: '8px',
          borderRadius: '8px',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center'
        }}>
          <Brain size={22} color="#050508" />
        </div>
        <div>
          <h2 style={{ fontSize: '18px', fontWeight: '700' }} className="text-gradient">
            INTERVIEW.AI
          </h2>
          <p style={{ fontSize: '10px', color: 'var(--text-muted)', letterSpacing: '0.05em' }}>
            LLM-POWERED SIMULATIONS
          </p>
        </div>
      </div>

      {user && (
        <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
          <div style={{ textAlign: 'right', display: 'none', md: 'block' }}>
            <p style={{ fontSize: '13px', color: 'var(--text-primary)', fontWeight: '500' }}>
              {user.username}
            </p>
            <p style={{ fontSize: '11px', color: 'var(--text-muted)' }}>
              Candidate
            </p>
          </div>

          <button 
            className="btn-secondary" 
            onClick={() => setShowSettings(!showSettings)}
            style={{ padding: '8px 12px', display: 'flex', alignItems: 'center', gap: '6px' }}
          >
            <Settings size={16} />
            <span style={{ fontSize: '13px' }}>API Keys</span>
          </button>

          <button 
            className="btn-secondary" 
            onClick={onLogout}
            style={{ 
              padding: '8px 12px', 
              color: 'var(--danger)', 
              borderColor: 'rgba(239, 68, 68, 0.15)',
              display: 'flex', 
              alignItems: 'center', 
              gap: '6px' 
            }}
          >
            <LogOut size={16} />
            <span style={{ fontSize: '13px' }}>Sign Out</span>
          </button>
        </div>
      )}

      {/* Settings Modal Dropdown */}
      {showSettings && (
        <div className="glass-panel animate-fade-in" style={{
          position: 'absolute',
          right: '24px',
          top: '70px',
          width: '320px',
          padding: '20px',
          zIndex: 101,
          boxShadow: '0 10px 25px rgba(0,0,0,0.5)',
          background: 'var(--bg-secondary)'
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '16px' }}>
            <Key size={18} className="text-gradient" />
            <h3 style={{ fontSize: '16px' }}>Custom API Settings</h3>
          </div>
          
          <form onSubmit={handleSaveKeys}>
            <div style={{ marginBottom: '14px' }}>
              <label style={{ display: 'block', fontSize: '11px', color: 'var(--text-secondary)', marginBottom: '6px' }}>
                GEMINI API KEY (Optional)
              </label>
              <input
                type="password"
                className="input-field"
                placeholder="AIzaSy..."
                value={geminiKey}
                onChange={(e) => setGeminiKey(e.target.value)}
                style={{ fontSize: '13px' }}
              />
            </div>
            
            <div style={{ marginBottom: '18px' }}>
              <label style={{ display: 'block', fontSize: '11px', color: 'var(--text-secondary)', marginBottom: '6px' }}>
                OPENAI API KEY (Optional)
              </label>
              <input
                type="password"
                className="input-field"
                placeholder="sk-proj-..."
                value={openaiKey}
                onChange={(e) => setOpenaiKey(e.target.value)}
                style={{ fontSize: '13px' }}
              />
            </div>

            <p style={{ fontSize: '11px', color: 'var(--text-muted)', marginBottom: '16px', display: 'flex', gap: '6px' }}>
              <AlertCircle size={14} style={{ flexShrink: 0 }} />
              If keys are omitted, the assistant operates in simulated mock mode with pre-configured questions and keyword evaluations.
            </p>

            <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px' }}>
              <button 
                type="button" 
                className="btn-secondary" 
                onClick={() => setShowSettings(false)}
                style={{ padding: '8px 14px', fontSize: '13px' }}
              >
                Close
              </button>
              <button 
                type="submit" 
                className="btn-primary" 
                style={{ padding: '8px 14px', fontSize: '13px' }}
              >
                {saveStatus ? <Check size={16} /> : 'Save Keys'}
              </button>
            </div>
          </form>
        </div>
      )}
    </nav>
  );
}
