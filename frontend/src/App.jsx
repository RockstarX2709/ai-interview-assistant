import React, { useState, useEffect } from 'react';
import Navbar from './components/Navbar';
import Auth from './components/Auth';
import Dashboard from './components/Dashboard';
import InterviewArea from './components/InterviewArea';
import ReportView from './components/ReportView';

export default function App() {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(localStorage.getItem('auth_token'));
  const [currentView, setCurrentView] = useState('dashboard'); // dashboard, interview, report
  const [activeSession, setActiveSession] = useState(null);
  const [activeReport, setActiveReport] = useState(null);
  const [loading, setLoading] = useState(true);

  // Settings for custom API keys
  const [apiSettings, setApiSettings] = useState(() => {
    const saved = localStorage.getItem('user_api_settings');
    return saved ? JSON.parse(saved) : { geminiKey: '', openaiKey: '' };
  });

  useEffect(() => {
    checkCurrentUser();
  }, [token]);

  const checkCurrentUser = async () => {
    if (!token) {
      setUser(null);
      setLoading(false);
      return;
    }

    try {
      const res = await fetch('/api/auth/me', {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (res.ok) {
        const userData = await res.json();
        setUser(userData);
      } else {
        // Token expired or invalid
        handleLogout();
      }
    } catch (e) {
      console.error("Error authenticating current user:", e);
    } finally {
      setLoading(false);
    }
  };

  const handleAuthSuccess = (userData, accessToken) => {
    setToken(accessToken);
    setUser(userData);
    setCurrentView('dashboard');
  };

  const handleLogout = () => {
    localStorage.removeItem('auth_token');
    setToken(null);
    setUser(null);
    setCurrentView('dashboard');
  };

  const handleStartSession = (session) => {
    setActiveSession(session);
    setCurrentView('interview');
  };

  const handleInterviewCompleted = (reportData) => {
    setActiveReport(reportData);
    setCurrentView('report');
  };

  const handleSelectSession = async (session) => {
    setActiveSession(session);
    if (session.status === 'completed') {
      try {
        // If completed, feedback report is saved as stringified JSON in the DB
        // Let's parse it
        const report = session.feedback_report ? JSON.parse(session.feedback_report) : null;
        setActiveReport(report);
        setCurrentView('report');
      } catch (e) {
        console.error("Failed parsing completed report:", e);
        setActiveReport(session.feedback_report);
        setCurrentView('report');
      }
    } else {
      // Resume started session
      setCurrentView('interview');
    }
  };

  const handleBackToDashboard = () => {
    setActiveSession(null);
    setActiveReport(null);
    setCurrentView('dashboard');
  };

  if (loading) {
    return (
      <div style={{
        height: '100vh',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        background: 'var(--bg-primary)'
      }}>
        <div style={{
          width: '40px',
          height: '40px',
          border: '3px solid var(--border-color)',
          borderTopColor: 'var(--accent-cyan)',
          borderRadius: '50%',
          animation: 'pulseGlow 1.2s infinite'
        }}></div>
      </div>
    );
  }

  return (
    <div style={{ minHeight: '100vh', background: 'var(--bg-primary)', display: 'flex', flexDirection: 'column' }}>
      <Navbar 
        user={user} 
        onLogout={handleLogout} 
        settings={apiSettings} 
        setSettings={setApiSettings} 
      />

      <main style={{ flexGrow: 1 }}>
        {!user ? (
          <Auth onAuthSuccess={handleAuthSuccess} />
        ) : (
          <>
            {currentView === 'dashboard' && (
              <Dashboard 
                token={token} 
                onStartSession={handleStartSession} 
                onSelectSession={handleSelectSession} 
              />
            )}
            {currentView === 'interview' && (
              <InterviewArea 
                token={token} 
                session={activeSession} 
                onInterviewCompleted={handleInterviewCompleted}
                settings={apiSettings}
              />
            )}
            {currentView === 'report' && (
              <ReportView 
                report={activeReport} 
                session={activeSession} 
                onBackToDashboard={handleBackToDashboard}
              />
            )}
          </>
        )}
      </main>
    </div>
  );
}
