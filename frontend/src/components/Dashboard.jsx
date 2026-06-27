import React, { useState, useEffect } from 'react';
import { Play, Upload, FileText, ChevronRight, BarChart2, Calendar, Award, BookOpen, Check, AlertCircle } from 'lucide-react';

export default function Dashboard({ token, onStartSession, onSelectSession }) {
  const [analytics, setAnalytics] = useState(null);
  const [topic, setTopic] = useState('DSA');
  const [difficulty, setDifficulty] = useState('Medium');
  
  // Document states
  const [documents, setDocuments] = useState([]);
  const [selectedDocIds, setSelectedDocIds] = useState([]);
  const [uploading, setUploading] = useState(false);
  const [uploadError, setUploadError] = useState('');
  const [uploadSuccess, setUploadSuccess] = useState(false);

  useEffect(() => {
    fetchAnalytics();
    fetchDocuments();
  }, [token]);

  const fetchAnalytics = async () => {
    try {
      const res = await fetch('/api/analytics', {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setAnalytics(data);
      }
    } catch (e) {
      console.error("Error fetching analytics:", e);
    }
  };

  const fetchDocuments = async () => {
    try {
      const res = await fetch('/api/documents', {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setDocuments(data);
      }
    } catch (e) {
      console.error("Error fetching docs:", e);
    }
  };

  const handleFileUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    setUploading(true);
    setUploadError('');
    setUploadSuccess(false);

    const formData = new FormData();
    formData.append('file', file);

    try {
      const res = await fetch('/api/documents/upload', {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${token}` },
        body: formData
      });
      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.detail || 'Upload failed');
      }
      setDocuments(prev => [...prev, data]);
      setUploadSuccess(true);
      setTimeout(() => setUploadSuccess(false), 2500);
    } catch (err) {
      setUploadError(err.message);
    } finally {
      setUploading(false);
    }
  };

  const handleToggleDoc = (docId) => {
    setSelectedDocIds(prev => 
      prev.includes(docId) ? prev.filter(id => id !== docId) : [...prev, docId]
    );
  };

  const handleCreateSession = async () => {
    try {
      const res = await fetch('/api/interviews', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
          topic,
          difficulty,
          document_ids: selectedDocIds
        })
      });
      if (res.ok) {
        const session = await res.json();
        onStartSession(session);
      }
    } catch (e) {
      console.error("Error creating session:", e);
    }
  };

  // Safe analytics values
  const totalInterviews = analytics?.total_interviews || 0;
  const averageScore = analytics?.average_score || 0;
  const recentSessions = analytics?.recent_sessions || [];
  const topicBreakdown = analytics?.topic_breakdown || { DSA: 0, DBMS: 0, OOP: 0, OS: 0, CN: 0 };
  const scoreHistory = analytics?.score_history || [];

  return (
    <div style={{ padding: '0 24px 40px 24px' }}>
      
      {/* Banner */}
      <div className="glass-panel animate-fade-in" style={{
        padding: '30px',
        marginBottom: '24px',
        background: 'linear-gradient(135deg, rgba(18,21,28,0.85) 0%, rgba(10,11,14,0.9) 100%)',
        position: 'relative',
        overflow: 'hidden'
      }}>
        <div style={{ position: 'relative', zIndex: 2 }}>
          <h1 style={{ fontSize: '28px', fontWeight: '800', marginBottom: '8px' }}>
            Ready to <span className="text-gradient">Optimize</span> Your Knowledge?
          </h1>
          <p style={{ color: 'var(--text-secondary)', maxWidth: '600px', fontSize: '14px' }}>
            Simulate realistic engineering technical rounds. Configure topics, leverage custom vector RAG from resumes/files, and receive instant post-interview feedback scorecards.
          </p>
        </div>
        <div style={{
          position: 'absolute',
          right: '5%',
          top: '-20%',
          width: '180px',
          height: '180px',
          borderRadius: '50%',
          background: 'radial-gradient(circle, rgba(0, 242, 254, 0.08) 0%, rgba(0,0,0,0) 70%)',
          filter: 'blur(30px)'
        }}></div>
      </div>

      {/* Metrics Row */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))',
        gap: '20px',
        marginBottom: '24px'
      }}>
        <div className="glass-panel" style={{ padding: '20px', display: 'flex', alignItems: 'center', gap: '16px' }}>
          <div style={{ background: 'rgba(0, 242, 254, 0.08)', padding: '12px', borderRadius: '12px', color: 'var(--accent-cyan)' }}>
            <Award size={24} />
          </div>
          <div>
            <p style={{ fontSize: '12px', color: 'var(--text-secondary)' }}>TOTAL INTERVIEWS</p>
            <h3 style={{ fontSize: '22px', fontWeight: '800' }}>{totalInterviews}</h3>
          </div>
        </div>

        <div className="glass-panel" style={{ padding: '20px', display: 'flex', alignItems: 'center', gap: '16px' }}>
          <div style={{ background: 'rgba(79, 172, 254, 0.08)', padding: '12px', borderRadius: '12px', color: 'var(--accent-blue)' }}>
            <BookOpen size={24} />
          </div>
          <div>
            <p style={{ fontSize: '12px', color: 'var(--text-secondary)' }}>AVERAGE SCORE</p>
            <h3 style={{ fontSize: '22px', fontWeight: '800' }}>
              {totalInterviews > 0 ? `${averageScore}%` : 'N/A'}
            </h3>
          </div>
        </div>

        <div className="glass-panel" style={{ padding: '20px', display: 'flex', alignItems: 'center', gap: '16px' }}>
          <div style={{ background: 'rgba(127, 0, 255, 0.08)', padding: '12px', borderRadius: '12px', color: 'var(--accent-purple)' }}>
            <FileText size={24} />
          </div>
          <div>
            <p style={{ fontSize: '12px', color: 'var(--text-secondary)' }}>DOCUMENTS INDEXED</p>
            <h3 style={{ fontSize: '22px', fontWeight: '800' }}>{documents.length}</h3>
          </div>
        </div>
      </div>

      <div className="dashboard-grid">
        
        {/* Left Side: Launch Panel & Documents (7 cols) */}
        <div style={{ gridColumn: 'span 7', display: 'flex', flexDirection: 'column', gap: '24px' }}>
          
          {/* Configure Panel */}
          <div className="glass-panel" style={{ padding: '24px' }}>
            <h3 style={{ fontSize: '18px', marginBottom: '20px', fontWeight: '700' }}>
              Configure Simulation Room
            </h3>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px', marginBottom: '20px' }}>
              <div>
                <label style={{ display: 'block', fontSize: '11px', color: 'var(--text-secondary)', marginBottom: '8px', fontWeight: '600' }}>
                  CHOOSE CORE TOPIC
                </label>
                <select 
                  className="input-field" 
                  value={topic} 
                  onChange={(e) => setTopic(e.target.value)}
                  style={{ cursor: 'pointer' }}
                >
                  <option value="DSA">Data Structures & Algorithms</option>
                  <option value="DBMS">Database Management Systems</option>
                  <option value="OOP">Object Oriented Programming</option>
                  <option value="OS">Operating Systems</option>
                  <option value="CN">Computer Networks</option>
                </select>
              </div>

              <div>
                <label style={{ display: 'block', fontSize: '11px', color: 'var(--text-secondary)', marginBottom: '8px', fontWeight: '600' }}>
                  DIFFICULTY LEVEL
                </label>
                <select 
                  className="input-field" 
                  value={difficulty} 
                  onChange={(e) => setDifficulty(e.target.value)}
                  style={{ cursor: 'pointer' }}
                >
                  <option value="Easy">Easy</option>
                  <option value="Medium">Medium (Recommended)</option>
                  <option value="Hard">Hard / Senior Architect</option>
                </select>
              </div>
            </div>

            {/* RAG Segment */}
            <div style={{ marginBottom: '24px' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '10px' }}>
                <label style={{ fontSize: '11px', color: 'var(--text-secondary)', fontWeight: '600' }}>
                  INCORPORATE RAG DOCUMENTS ({selectedDocIds.length} SELECTED)
                </label>
                
                <label style={{ 
                  display: 'inline-flex', 
                  alignItems: 'center', 
                  gap: '6px', 
                  fontSize: '11px', 
                  color: 'var(--accent-cyan)', 
                  cursor: 'pointer' 
                }}>
                  <Upload size={12} />
                  <span>Upload Doc (.pdf, .txt)</span>
                  <input 
                    type="file" 
                    accept=".pdf,.txt" 
                    onChange={handleFileUpload} 
                    style={{ display: 'none' }} 
                  />
                </label>
              </div>

              {uploading && <p style={{ fontSize: '11px', color: 'var(--accent-blue)', marginBottom: '8px' }}>Parsing file content and generating vectors...</p>}
              {uploadSuccess && <p style={{ fontSize: '11px', color: 'var(--success)', marginBottom: '8px', display: 'flex', alignItems: 'center', gap: '4px' }}><Check size={12} /> File integrated successfully!</p>}
              {uploadError && <p style={{ fontSize: '11px', color: 'var(--danger)', marginBottom: '8px', display: 'flex', alignItems: 'center', gap: '4px' }}><AlertCircle size={12} /> {uploadError}</p>}

              <div style={{
                maxHeight: '120px',
                overflowY: 'auto',
                border: '1px solid var(--border-color)',
                borderRadius: '8px',
                background: 'rgba(0,0,0,0.15)',
                padding: '8px'
              }}>
                {documents.length === 0 ? (
                  <p style={{ fontSize: '12px', color: 'var(--text-muted)', textAlign: 'center', padding: '10px 0' }}>
                    No reference documents uploaded yet. Upload a syllabus or resume to query questions against it.
                  </p>
                ) : (
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
                    {documents.map(doc => {
                      const isSelected = selectedDocIds.includes(doc.id);
                      return (
                        <div 
                          key={doc.id}
                          onClick={() => handleToggleDoc(doc.id)}
                          style={{
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'space-between',
                            padding: '8px 12px',
                            background: isSelected ? 'rgba(0, 242, 254, 0.05)' : 'transparent',
                            border: `1px solid ${isSelected ? 'rgba(0, 242, 254, 0.2)' : 'transparent'}`,
                            borderRadius: '6px',
                            cursor: 'pointer',
                            transition: 'all 0.2s'
                          }}
                        >
                          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', width: '85%' }}>
                            <FileText size={14} color={isSelected ? 'var(--accent-cyan)' : 'var(--text-muted)'} />
                            <span style={{ fontSize: '12px', textOverflow: 'ellipsis', overflow: 'hidden', whiteSpace: 'nowrap' }}>
                              {doc.filename}
                            </span>
                          </div>
                          <div style={{
                            width: '14px',
                            height: '14px',
                            border: '1px solid var(--text-muted)',
                            borderRadius: '3px',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            background: isSelected ? 'var(--accent-cyan)' : 'transparent',
                            borderColor: isSelected ? 'var(--accent-cyan)' : 'var(--text-muted)'
                          }}>
                            {isSelected && <Check size={10} color="#000" strokeWidth={3} />}
                          </div>
                        </div>
                      );
                    })}
                  </div>
                )}
              </div>
            </div>

            <button 
              className="btn-primary" 
              onClick={handleCreateSession}
              style={{ width: '100%', justifyContent: 'center', padding: '12px' }}
            >
              <Play size={16} fill="currentColor" />
              <span>Initialize Mock Session</span>
            </button>
          </div>

          {/* Past History */}
          <div className="glass-panel" style={{ padding: '24px' }}>
            <h3 style={{ fontSize: '18px', marginBottom: '16px', fontWeight: '700' }}>
              Mock Session History
            </h3>

            {recentSessions.length === 0 ? (
              <p style={{ fontSize: '13px', color: 'var(--text-muted)', textAlign: 'center', padding: '30px 0' }}>
                No mock rounds completed yet. Initiate your first session above!
              </p>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                {recentSessions.map((session) => (
                  <div 
                    key={session.id}
                    className="glass-panel"
                    onClick={() => onSelectSession(session)}
                    style={{
                      padding: '16px',
                      background: 'rgba(255, 255, 255, 0.02)',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      cursor: 'pointer'
                    }}
                  >
                    <div>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
                        <span style={{ 
                          fontSize: '12px', 
                          fontWeight: '600', 
                          background: 'var(--bg-tertiary)', 
                          padding: '2px 8px', 
                          borderRadius: '4px',
                          color: 'var(--accent-blue)'
                        }}>
                          {session.topic}
                        </span>
                        <span style={{ fontSize: '12px', color: 'var(--text-secondary)' }}>
                          {session.difficulty}
                        </span>
                      </div>
                      <p style={{ fontSize: '11px', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '4px' }}>
                        <Calendar size={12} />
                        {new Date(session.created_at).toLocaleDateString()}
                      </p>
                    </div>

                    <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                      {session.status === 'completed' ? (
                        <div style={{ textAlign: 'right' }}>
                          <span style={{ 
                            fontSize: '18px', 
                            fontWeight: '800', 
                            color: session.score >= 70 ? 'var(--success)' : session.score >= 50 ? 'var(--warning)' : 'var(--danger)'
                          }}>
                            {session.score}%
                          </span>
                          <p style={{ fontSize: '9px', color: 'var(--text-muted)' }}>Score</p>
                        </div>
                      ) : (
                        <span style={{ 
                          fontSize: '11px', 
                          color: 'var(--warning)', 
                          background: 'rgba(245, 158, 11, 0.08)',
                          padding: '4px 8px',
                          borderRadius: '6px'
                        }}>
                          In Progress
                        </span>
                      )}
                      <ChevronRight size={16} color="var(--text-muted)" />
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Right Side: Analytics Visualizations (5 cols) */}
        <div style={{ gridColumn: 'span 5', display: 'flex', flexDirection: 'column', gap: '24px' }}>
          
          {/* Skill Performance Graph */}
          <div className="glass-panel" style={{ padding: '24px' }}>
            <h3 style={{ fontSize: '18px', marginBottom: '6px', fontWeight: '700' }}>
              Sub-Topic Proficiency
            </h3>
            <p style={{ fontSize: '12px', color: 'var(--text-muted)', marginBottom: '20px' }}>
              Averages computed from evaluated sessions.
            </p>

            {/* Custom SVG Bar Chart */}
            <div style={{ position: 'relative', width: '100%', height: '220px', display: 'flex', flexDirection: 'column', gap: '12px' }}>
              {Object.entries(topicBreakdown).map(([name, score]) => (
                <div key={name} style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px' }}>
                    <span style={{ fontWeight: '500' }}>{name}</span>
                    <span style={{ color: score > 0 ? 'var(--accent-cyan)' : 'var(--text-muted)' }}>
                      {score > 0 ? `${score}%` : 'No data'}
                    </span>
                  </div>
                  <div style={{ 
                    height: '8px', 
                    background: 'var(--bg-tertiary)', 
                    borderRadius: '4px',
                    overflow: 'hidden',
                    position: 'relative'
                  }}>
                    <div style={{
                      width: `${score}%`,
                      height: '100%',
                      background: 'linear-gradient(90deg, var(--accent-cyan), var(--accent-blue))',
                      borderRadius: '4px',
                      transition: 'width 0.8s cubic-bezier(0.4, 0, 0.2, 1)'
                    }}></div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Progress Over Time Graph */}
          <div className="glass-panel" style={{ padding: '24px' }}>
            <h3 style={{ fontSize: '18px', marginBottom: '6px', fontWeight: '700' }}>
              Score Trend
            </h3>
            <p style={{ fontSize: '12px', color: 'var(--text-muted)', marginBottom: '20px' }}>
              Chronological score progression metrics.
            </p>

            {scoreHistory.length < 2 ? (
              <div style={{ 
                height: '140px', 
                display: 'flex', 
                alignItems: 'center', 
                justifyContent: 'center',
                border: '1px dashed var(--border-color)',
                borderRadius: '8px',
                color: 'var(--text-muted)',
                fontSize: '12px'
              }}>
                Complete 2+ interviews to render progression trends.
              </div>
            ) : (
              <div style={{ width: '100%', height: '140px' }}>
                {/* SVG Line Graph */}
                <svg viewBox="0 0 300 120" style={{ width: '100%', height: '100%', overflow: 'visible' }}>
                  <defs>
                    <linearGradient id="chart-grad" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor="var(--accent-cyan)" stopOpacity="0.4"/>
                      <stop offset="100%" stopColor="var(--accent-cyan)" stopOpacity="0"/>
                    </linearGradient>
                  </defs>
                  
                  {/* Grid Lines */}
                  <line x1="0" y1="20" x2="300" y2="20" stroke="rgba(255,255,255,0.05)" />
                  <line x1="0" y1="60" x2="300" y2="60" stroke="rgba(255,255,255,0.05)" />
                  <line x1="0" y1="100" x2="300" y2="100" stroke="rgba(255,255,255,0.05)" />
                  
                  {/* Draw Line and Area */}
                  {(() => {
                    const maxPt = scoreHistory.length - 1;
                    const coords = scoreHistory.map((pt, i) => {
                      const x = maxPt > 0 ? (i / maxPt) * 290 + 5 : 150;
                      // map 0-100 score to 100-20 svg coordinates
                      const y = 100 - (pt.score / 100) * 80;
                      return { x, y, ...pt };
                    });
                    
                    const lineD = `M ${coords.map(c => `${c.x} ${c.y}`).join(' L ')}`;
                    const areaD = `${lineD} L ${coords[coords.length-1].x} 100 L ${coords[0].x} 100 Z`;
                    
                    return (
                      <>
                        <path d={areaD} fill="url(#chart-grad)" />
                        <path d={lineD} fill="none" stroke="var(--accent-cyan)" strokeWidth="2" />
                        {coords.map((c, i) => (
                          <g key={i}>
                            <circle cx={c.x} cy={c.y} r="3" fill="var(--accent-blue)" />
                            <text x={c.x} y={c.y - 8} fontSize="8" fill="var(--text-primary)" textAnchor="middle">
                              {c.score}%
                            </text>
                            <text x={c.x} y="112" fontSize="7" fill="var(--text-muted)" textAnchor="middle">
                              {c.date}
                            </text>
                          </g>
                        ))}
                      </>
                    );
                  })()}
                </svg>
              </div>
            )}
          </div>
        </div>

      </div>

    </div>
  );
}
