import React from 'react';
import { LayoutDashboard, Award, CheckCircle, HelpCircle, BookOpen, AlertTriangle } from 'lucide-react';

export default function ReportView({ report, session, onBackToDashboard }) {
  // Gracefully parse report feedback if it is a JSON string
  let parsedReport = report;
  if (typeof report === 'string') {
    try {
      parsedReport = JSON.parse(report);
    } catch (e) {
      console.error("Failed to parse report feedback string:", e);
    }
  }

  const score = parsedReport?.score ?? 0;
  const correctness = parsedReport?.correctness ?? 0;
  const communication = parsedReport?.communication ?? 0;
  const concepts = parsedReport?.concepts ?? 0;
  const breakdown = parsedReport?.breakdown || 'No evaluation report available.';
  const suggestedStudy = parsedReport?.suggested_study || '';

  // Get score color
  const getScoreColor = (val) => {
    if (val >= 70) return 'var(--success)';
    if (val >= 50) return 'var(--warning)';
    return 'var(--danger)';
  };

  return (
    <div style={{
      maxWidth: '800px',
      margin: '0 auto 40px auto',
      padding: '0 24px',
      animation: 'fadeIn 0.4s ease-out'
    }}>
      
      {/* Back button */}
      <button 
        className="btn-secondary" 
        onClick={onBackToDashboard}
        style={{ marginBottom: '24px', display: 'flex', alignItems: 'center', gap: '8px' }}
      >
        <LayoutDashboard size={16} />
        <span>Return to Dashboard</span>
      </button>

      {/* Main Score Card */}
      <div className="glass-panel" style={{
        padding: '40px',
        marginBottom: '24px',
        background: 'linear-gradient(135deg, rgba(18,21,28,0.9) 0%, rgba(10,11,14,0.95) 100%)',
        textAlign: 'center',
        position: 'relative',
        overflow: 'hidden'
      }}>
        {/* Glow Background */}
        <div style={{
          position: 'absolute',
          top: '50%',
          left: '50%',
          transform: 'translate(-50%, -50%)',
          width: '200px',
          height: '200px',
          borderRadius: '50%',
          background: `radial-gradient(circle, ${getScoreColor(score)} 0%, rgba(0,0,0,0) 70%)`,
          filter: 'blur(50px)',
          opacity: 0.15,
          zIndex: 0
        }}></div>

        <div style={{ position: 'relative', zIndex: 1 }}>
          <span style={{ 
            fontSize: '11px', 
            fontWeight: '700', 
            color: 'var(--accent-cyan)', 
            background: 'var(--bg-tertiary)',
            padding: '4px 12px',
            borderRadius: '6px',
            letterSpacing: '0.05em'
          }}>
            COMPLETED REPORT
          </span>
          <h2 style={{ fontSize: '28px', fontWeight: '800', marginTop: '16px', marginBottom: '20px' }}>
            Technical Evaluation: {session.topic}
          </h2>

          {/* Large Circle score */}
          <div style={{
            width: '130px',
            height: '130px',
            borderRadius: '50%',
            border: `4px solid ${getScoreColor(score)}`,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            margin: '0 auto 24px auto',
            boxShadow: `0 0 25px ${getScoreColor(score)}40`,
            background: 'rgba(0,0,0,0.2)'
          }}>
            <span style={{ fontSize: '36px', fontWeight: '800', color: getScoreColor(score), lineHeight: '1' }}>
              {score}%
            </span>
            <span style={{ fontSize: '10px', color: 'var(--text-secondary)', fontWeight: '600', textTransform: 'uppercase', letterSpacing: '0.05em', marginTop: '4px' }}>
              Overall
            </span>
          </div>

          {/* Category breakdown rows */}
          <div style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
            gap: '24px',
            maxWidth: '600px',
            margin: '0 auto',
            textAlign: 'left'
          }}>
            
            {/* Correctness */}
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px', marginBottom: '6px' }}>
                <span style={{ color: 'var(--text-secondary)', display: 'flex', alignItems: 'center', gap: '4px' }}>
                  <CheckCircle size={14} color="var(--success)" /> Correctness
                </span>
                <span style={{ fontWeight: '600' }}>{correctness}%</span>
              </div>
              <div style={{ height: '6px', background: 'var(--bg-tertiary)', borderRadius: '3px', overflow: 'hidden' }}>
                <div style={{ width: `${correctness}%`, height: '100%', background: 'var(--success)' }}></div>
              </div>
            </div>

            {/* Communication */}
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px', marginBottom: '6px' }}>
                <span style={{ color: 'var(--text-secondary)', display: 'flex', alignItems: 'center', gap: '4px' }}>
                  <HelpCircle size={14} color="var(--accent-blue)" /> Communication
                </span>
                <span style={{ fontWeight: '600' }}>{communication}%</span>
              </div>
              <div style={{ height: '6px', background: 'var(--bg-tertiary)', borderRadius: '3px', overflow: 'hidden' }}>
                <div style={{ width: `${communication}%`, height: '100%', background: 'var(--accent-blue)' }}></div>
              </div>
            </div>

            {/* Concept mastery */}
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px', marginBottom: '6px' }}>
                <span style={{ color: 'var(--text-secondary)', display: 'flex', alignItems: 'center', gap: '4px' }}>
                  <Award size={14} color="var(--accent-cyan)" /> Concept Depth
                </span>
                <span style={{ fontWeight: '600' }}>{concepts}%</span>
              </div>
              <div style={{ height: '6px', background: 'var(--bg-tertiary)', borderRadius: '3px', overflow: 'hidden' }}>
                <div style={{ width: `${concepts}%`, height: '100%', background: 'var(--accent-cyan)' }}></div>
              </div>
            </div>

          </div>

        </div>
      </div>

      {/* Narrative report breakdown */}
      <div className="glass-panel" style={{ padding: '30px', marginBottom: '24px', textAlign: 'left' }}>
        <h3 style={{ fontSize: '18px', marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px', fontWeight: '700' }} className="text-gradient">
          <BookOpen size={18} /> Performance Narrative
        </h3>
        
        {/* Render markdown style */}
        <div style={{ fontSize: '14px', color: 'var(--text-primary)', display: 'flex', flexDirection: 'column', gap: '12px' }}>
          {breakdown.split('\n').map((line, idx) => {
            if (line.startsWith('###')) {
              return <h4 key={idx} style={{ marginTop: '12px', fontSize: '15px', color: 'var(--text-primary)', fontWeight: '700' }}>{line.replace('###', '')}</h4>;
            }
            if (line.startsWith('####')) {
              return <h5 key={idx} style={{ marginTop: '10px', fontSize: '14px', color: 'var(--accent-cyan)', fontWeight: '600' }}>{line.replace('####', '')}</h5>;
            }
            if (line.startsWith('-')) {
              return <li key={idx} style={{ marginLeft: '20px', color: 'var(--text-secondary)' }}>{line.replace('-', '').trim()}</li>;
            }
            return <p key={idx} style={{ color: 'var(--text-secondary)' }}>{line}</p>;
          })}
        </div>
      </div>

      {/* Suggested Study guides */}
      {suggestedStudy && (
        <div className="glass-panel" style={{ padding: '30px', textAlign: 'left' }}>
          <h3 style={{ fontSize: '18px', marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px', fontWeight: '700' }} className="text-gradient-purple">
            <AlertTriangle size={18} /> Recommended Study Guide
          </h3>
          
          <div style={{ fontSize: '14px', color: 'var(--text-primary)', display: 'flex', flexDirection: 'column', gap: '10px' }}>
            {suggestedStudy.split('\n').map((line, idx) => {
              if (line.startsWith('####')) {
                return <h5 key={idx} style={{ marginTop: '8px', fontSize: '14px', color: 'var(--accent-purple)', fontWeight: '600' }}>{line.replace('####', '')}</h5>;
              }
              if (line.startsWith('-') || /^\d+\./.test(line)) {
                return <li key={idx} style={{ marginLeft: '20px', color: 'var(--text-secondary)' }}>{line.replace(/^(-|\d+\.)/, '').trim()}</li>;
              }
              return <p key={idx} style={{ color: 'var(--text-secondary)' }}>{line}</p>;
            })}
          </div>
        </div>
      )}

    </div>
  );
}
