import React, { useState, useEffect } from 'react';
import { useAuth } from './context/AuthContext';
import { Navbar } from './components/Navbar';
import { Dashboard } from './components/Dashboard';
import { InterviewWorkspace } from './components/InterviewWorkspace';
import { ScorecardModal } from './components/ScorecardModal';
import { SessionHistory } from './components/SessionHistory';
import { DocumentManager } from './components/DocumentManager';
import { AuthModal } from './components/AuthModal';
import { api } from './services/api';
import { Difficulty, InterviewSession, Mode, SessionEvaluation, Topic } from './types';

export const App: React.FC = () => {
  const { user } = useAuth();
  const [currentSession, setCurrentSession] = useState<InterviewSession | null>(null);
  const [sessionsList, setSessionsList] = useState<InterviewSession[]>([]);
  const [currentEvaluation, setCurrentEvaluation] = useState<SessionEvaluation | null>(null);

  // Modals
  const [isAuthOpen, setIsAuthOpen] = useState(false);
  const [isHistoryOpen, setIsHistoryOpen] = useState(false);
  const [isDocsOpen, setIsDocsOpen] = useState(false);
  const [isScorecardOpen, setIsScorecardOpen] = useState(false);
  const [isLoading, setIsLoading] = useState(false);

  // Load session list if user is logged in
  useEffect(() => {
    if (user) {
      loadSessions();
    } else {
      setSessionsList([]);
      setCurrentSession(null);
    }
  }, [user]);

  const loadSessions = async () => {
    try {
      const list = await api.listSessions();
      setSessionsList(list);
    } catch (e) {
      console.error('Failed to load session history:', e);
    }
  };

  // Start new interview
  const handleStartInterview = async (topic: Topic, difficulty: Difficulty, mode: Mode) => {
    if (!user) {
      setIsAuthOpen(true);
      return;
    }

    setIsLoading(true);
    try {
      const session = await api.createSession(topic, difficulty, mode);
      setCurrentSession(session);
      setCurrentEvaluation(null);
      await loadSessions();
    } catch (err: any) {
      alert(err.message || 'Failed to start interview');
    } finally {
      setIsLoading(false);
    }
  };

  // Send message in session
  const handleSendMessage = async (content: string, codeSnippet?: string, language?: string) => {
    if (!currentSession) return;

    setIsLoading(true);
    try {
      const aiReply = await api.sendMessage(currentSession.id, content, codeSnippet, language);
      
      // Update local session messages
      setCurrentSession((prev) => {
        if (!prev) return prev;
        const updatedMsgs = [
          ...(prev.messages || []),
          {
            id: 'temp-user-' + Date.now(),
            session_id: prev.id,
            role: 'user' as const,
            content,
            code_snippet: codeSnippet,
            language,
            created_at: new Date().toISOString(),
          },
          aiReply,
        ];
        return { ...prev, messages: updatedMsgs };
      });
    } catch (err: any) {
      alert(err.message || 'Failed to send response');
    } finally {
      setIsLoading(false);
    }
  };

  // End and evaluate interview
  const handleEndInterview = async () => {
    if (!currentSession) return;

    setIsLoading(true);
    try {
      const evalReport = await api.evaluateSession(currentSession.id);
      setCurrentEvaluation(evalReport);
      setCurrentSession((prev) => (prev ? { ...prev, status: 'COMPLETED', evaluation: evalReport } : prev));
      setIsScorecardOpen(true);
      await loadSessions();
    } catch (err: any) {
      alert(err.message || 'Failed to generate evaluation');
    } finally {
      setIsLoading(false);
    }
  };

  // Select past session from history
  const handleSelectSession = async (sessionId: string) => {
    try {
      const session = await api.getSession(sessionId);
      setCurrentSession(session);
      if (session.evaluation) {
        setCurrentEvaluation(session.evaluation);
      }
    } catch (e) {
      console.error('Failed to load past session:', e);
    }
  };

  return (
    <div className="min-h-screen bg-[#0b0f19] text-slate-100 flex flex-col font-sans">
      <Navbar
        onOpenHistory={() => {
          if (!user) setIsAuthOpen(true);
          else setIsHistoryOpen(true);
        }}
        onOpenDocs={() => {
          if (!user) setIsAuthOpen(true);
          else setIsDocsOpen(true);
        }}
        onNewInterview={() => {
          setCurrentSession(null);
          setCurrentEvaluation(null);
        }}
        onOpenAuth={() => setIsAuthOpen(true)}
        activeSessionTopic={currentSession ? currentSession.topic : undefined}
      />

      <main className="flex-1">
        {currentSession ? (
          <InterviewWorkspace
            session={currentSession}
            onSendMessage={handleSendMessage}
            onEndInterview={handleEndInterview}
            isLoading={isLoading}
          />
        ) : (
          <Dashboard onStartInterview={handleStartInterview} />
        )}
      </main>

      {/* Modals & Drawers */}
      <AuthModal isOpen={isAuthOpen} onClose={() => setIsAuthOpen(false)} />
      <SessionHistory
        sessions={sessionsList}
        isOpen={isHistoryOpen}
        onClose={() => setIsHistoryOpen(false)}
        onSelectSession={handleSelectSession}
      />
      <DocumentManager isOpen={isDocsOpen} onClose={() => setIsDocsOpen(false)} />
      <ScorecardModal
        evaluation={currentEvaluation}
        isOpen={isScorecardOpen}
        onClose={() => setIsScorecardOpen(false)}
        onNewInterview={() => {
          setCurrentSession(null);
          setCurrentEvaluation(null);
        }}
      />
    </div>
  );
};
