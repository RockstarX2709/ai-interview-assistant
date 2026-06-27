import React, { useState, useEffect, useRef } from 'react';
import { Send, Clock, BookOpen, Brain, Terminal, FileCode, CheckCircle, ChevronRight } from 'lucide-react';

export default function InterviewArea({ token, session, onInterviewCompleted, settings }) {
  const [messages, setMessages] = useState([]);
  const [inputText, setInputText] = useState('');
  const [codeText, setCodeText] = useState('// Type your algorithms or SQL queries here...\n\n');
  const [loading, setLoading] = useState(false);
  const [grading, setGrading] = useState(false);
  const [seconds, setSeconds] = useState(0);

  // Auto-scroll ref
  const chatEndRef = useRef(null);

  useEffect(() => {
    fetchMessages();
    const interval = setInterval(() => {
      setSeconds(prev => prev + 1);
    }, 1000);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  const fetchMessages = async () => {
    try {
      const res = await fetch(`/api/interviews/${session.id}/messages`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setMessages(data);
      }
    } catch (e) {
      console.error("Error fetching messages:", e);
    }
  };

  const formatTime = (totalSecs) => {
    const mins = Math.floor(totalSecs / 60);
    const secs = totalSecs % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  const handleSendMessage = async (e) => {
    e.preventDefault();
    if (!inputText.trim() && !loading) return;

    const userText = inputText;
    setInputText('');
    setLoading(true);

    // Optimistically add user message to list locally
    const tempUserMsg = {
      id: Date.now(),
      sender: 'user',
      content: userText,
      timestamp: new Date().toISOString()
    };
    setMessages(prev => [...prev, tempUserMsg]);

    try {
      // Setup API headers
      const headers = {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      };
      if (settings.geminiKey) headers['x-gemini-key'] = settings.geminiKey;
      if (settings.openaiKey) headers['x-openai-key'] = settings.openaiKey;

      const res = await fetch(`/api/interviews/${session.id}/respond`, {
        method: 'POST',
        headers: headers,
        body: JSON.stringify({ content: userText })
      });

      if (res.ok) {
        const aiMsg = await res.json();
        setMessages(prev => [...prev, aiMsg]);
      } else {
        const errorData = await res.json();
        throw new Error(errorData.detail || 'Network error');
      }
    } catch (err) {
      console.error(err);
      setMessages(prev => [
        ...prev,
        {
          id: Date.now() + 1,
          sender: 'ai',
          content: `Connection Interrupted: ${err.message}. Please try resending your answer.`,
          timestamp: new Date().toISOString()
        }
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleGradeInterview = async () => {
    setGrading(true);
    try {
      const headers = {
        'Authorization': `Bearer ${token}`
      };
      if (settings.geminiKey) headers['x-gemini-key'] = settings.geminiKey;
      if (settings.openaiKey) headers['x-openai-key'] = settings.openaiKey;

      const res = await fetch(`/api/interviews/${session.id}/grade`, {
        method: 'POST',
        headers: headers
      });

      if (res.ok) {
        const report = await res.json();
        onInterviewCompleted(report);
      }
    } catch (e) {
      console.error("Grading failed:", e);
    } finally {
      setGrading(false);
    }
  };

  // Determine current turn count
  // messages total/2 gives current turn (AI-user count)
  const totalTurns = 3;
  const currentTurn = Math.min(Math.ceil((messages.filter(m => m.sender === 'user').length + 1)), totalTurns);
  const isInterviewFinished = messages.some(m => m.content.includes("The interview is now complete"));

  return (
    <div style={{
      height: 'calc(100vh - 120px)',
      margin: '0 24px',
      display: 'flex',
      flexDirection: 'column',
      gap: '16px'
    }}>
      
      {/* Simulation Header */}
      <div className="glass-panel" style={{
        padding: '16px 24px',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between'
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
          <div>
            <span style={{ 
              fontSize: '11px', 
              fontWeight: '600', 
              background: 'var(--bg-tertiary)', 
              padding: '4px 10px', 
              borderRadius: '6px',
              color: 'var(--accent-cyan)',
              marginRight: '10px'
            }}>
              {session.topic}
            </span>
            <span style={{ fontSize: '13px', color: 'var(--text-secondary)' }}>
              Difficulty: <strong>{session.difficulty}</strong>
            </span>
          </div>
          <div style={{ height: '16px', width: '1px', background: 'var(--border-color)', display: 'none', md: 'block' }}></div>
          <div style={{ display: 'none', md: 'flex', alignItems: 'center', gap: '8px', fontSize: '13px', color: 'var(--text-secondary)' }}>
            <span>Question Progress:</span>
            <div style={{
              width: '100px',
              height: '6px',
              background: 'var(--bg-tertiary)',
              borderRadius: '3px',
              overflow: 'hidden'
            }}>
              <div style={{
                width: `${(currentTurn / totalTurns) * 100}%`,
                height: '100%',
                background: 'var(--accent-cyan)',
                borderRadius: '3px'
              }}></div>
            </div>
            <span style={{ fontSize: '11px', color: 'var(--accent-cyan)', fontWeight: '600' }}>
              {currentTurn}/{totalTurns}
            </span>
          </div>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          <div style={{
            display: 'flex',
            alignItems: 'center',
            gap: '6px',
            background: 'var(--bg-secondary)',
            padding: '6px 12px',
            borderRadius: '6px',
            fontSize: '13px',
            fontFamily: 'var(--font-mono)'
          }}>
            <Clock size={14} color="var(--accent-cyan)" />
            <span>{formatTime(seconds)}</span>
          </div>

          {isInterviewFinished && (
            <button 
              className="btn-primary" 
              onClick={handleGradeInterview}
              disabled={grading}
              style={{
                padding: '6px 16px',
                fontSize: '13px',
                boxShadow: '0 0 15px rgba(16, 185, 129, 0.3)'
              }}
            >
              {grading ? 'Evaluating Answers...' : (
                <>
                  <CheckCircle size={14} />
                  <span>Submit & Grade</span>
                </>
              )}
            </button>
          )}
        </div>
      </div>

      {/* Main Workspace split */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(12, 1fr)',
        gap: '24px',
        flexGrow: 1,
        height: 'calc(100% - 100px)',
        overflow: 'hidden'
      }}>
        
        {/* Left Side Chat (7 columns) */}
        <div className="glass-panel" style={{
          gridColumn: 'span 7',
          display: 'flex',
          flexDirection: 'column',
          height: '100%',
          overflow: 'hidden',
          padding: '0'
        }}>
          {/* Chat Feed */}
          <div style={{
            flexGrow: 1,
            overflowY: 'auto',
            padding: '24px',
            display: 'flex',
            flexDirection: 'column',
            gap: '20px'
          }}>
            {messages.map((msg) => {
              const isAi = msg.sender === 'ai';
              return (
                <div 
                  key={msg.id}
                  style={{
                    display: 'flex',
                    justifyContent: isAi ? 'flex-start' : 'flex-end',
                    animation: 'fadeIn 0.3s ease-out'
                  }}
                >
                  <div style={{
                    display: 'flex',
                    flexDirection: 'column',
                    maxWidth: '85%',
                    gap: '4px'
                  }}>
                    <span style={{ 
                      fontSize: '10px', 
                      color: 'var(--text-muted)', 
                      alignSelf: isAi ? 'flex-start' : 'flex-end',
                      fontWeight: '600',
                      letterSpacing: '0.05em'
                    }}>
                      {isAi ? 'INTERVIEWER AI' : 'CANDIDATE (YOU)'}
                    </span>
                    <div style={{
                      background: isAi ? 'var(--bg-tertiary)' : 'linear-gradient(135deg, rgba(0, 242, 254, 0.08) 0%, rgba(79, 172, 254, 0.05) 100%)',
                      border: `1px solid ${isAi ? 'var(--border-color)' : 'rgba(0, 242, 254, 0.15)'}`,
                      padding: '16px 20px',
                      borderRadius: isAi ? '0px 16px 16px 16px' : '16px 0px 16px 16px',
                      color: 'var(--text-primary)',
                      fontSize: '14px',
                      whiteSpace: 'pre-wrap'
                    }}>
                      {msg.content}
                    </div>
                  </div>
                </div>
              );
            })}

            {loading && (
              <div style={{ display: 'flex', justifyContent: 'flex-start' }}>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
                  <span style={{ fontSize: '10px', color: 'var(--text-muted)', fontWeight: '600' }}>INTERVIEWER AI</span>
                  <div style={{
                    background: 'var(--bg-tertiary)',
                    border: '1px solid var(--border-color)',
                    padding: '14px 20px',
                    borderRadius: '0px 16px 16px 16px',
                    display: 'flex',
                    gap: '6px',
                    alignItems: 'center'
                  }}>
                    <span style={{ width: '6px', height: '6px', borderRadius: '50%', background: 'var(--accent-cyan)', animation: 'pulseGlow 1.2s infinite' }}></span>
                    <span style={{ width: '6px', height: '6px', borderRadius: '50%', background: 'var(--accent-cyan)', animation: 'pulseGlow 1.2s infinite 0.2s' }}></span>
                    <span style={{ width: '6px', height: '6px', borderRadius: '50%', background: 'var(--accent-cyan)', animation: 'pulseGlow 1.2s infinite 0.4s' }}></span>
                  </div>
                </div>
              </div>
            )}
            <div ref={chatEndRef} />
          </div>

          {/* Chat Form */}
          <form 
            onSubmit={handleSendMessage}
            style={{
              padding: '16px 24px',
              borderTop: '1px solid var(--border-color)',
              background: 'rgba(10,11,14,0.4)',
              display: 'flex',
              gap: '12px',
              alignItems: 'center'
            }}
          >
            <input
              type="text"
              value={inputText}
              onChange={(e) => setInputText(e.target.value)}
              placeholder={isInterviewFinished ? "Interview complete. Review report..." : "Type your technical response here..."}
              disabled={loading || isInterviewFinished}
              className="input-field"
              style={{ flexGrow: 1 }}
            />
            
            <button 
              type="submit" 
              className="btn-primary"
              disabled={loading || isInterviewFinished || !inputText.trim()}
              style={{ padding: '12px' }}
            >
              <Send size={16} />
            </button>
          </form>
        </div>

        {/* Right Side Scratchpad (5 columns) */}
        <div style={{ gridColumn: 'span 5', height: '100%' }}>
          <div className="code-editor-container" style={{ height: '100%' }}>
            
            <div className="code-editor-header">
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <Terminal size={14} color="var(--accent-cyan)" />
                <span style={{ fontSize: '11px', color: 'var(--text-secondary)', fontWeight: '600', letterSpacing: '0.05em' }}>
                  TECHNICAL SANDBOX / SCRATCHPAD
                </span>
              </div>
              <div style={{ display: 'flex', gap: '4px' }}>
                <span style={{ width: '8px', height: '8px', borderRadius: '50%', background: '#ff5f56' }}></span>
                <span style={{ width: '8px', height: '8px', borderRadius: '50%', background: '#ffbd2e' }}></span>
                <span style={{ width: '8px', height: '8px', borderRadius: '50%', background: '#27c93f' }}></span>
              </div>
            </div>

            <textarea
              className="code-editor-textarea"
              value={codeText}
              onChange={(e) => setCodeText(e.target.value)}
              placeholder="// Sandbox: Feel free to draft any diagrams, SQL queries or code functions here..."
            />

            <div style={{
              background: '#090c10',
              padding: '10px 16px',
              borderTop: '1px solid var(--border-color)',
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center'
            }}>
              <span style={{ fontSize: '11px', color: 'var(--text-muted)' }}>
                Press <strong>Ctrl</strong> to focus sandbox
              </span>
              <button 
                className="btn-secondary"
                onClick={() => {
                  // Append code to chat input field
                  setInputText(prev => prev + (prev ? '\n' : '') + '```\n' + codeText + '\n```');
                }}
                disabled={isInterviewFinished}
                style={{ 
                  padding: '4px 10px', 
                  fontSize: '11px', 
                  borderColor: 'rgba(0, 242, 254, 0.2)',
                  color: 'var(--accent-cyan)'
                }}
              >
                Insert code to answer
              </button>
            </div>
            
          </div>
        </div>

      </div>
    </div>
  );
}
