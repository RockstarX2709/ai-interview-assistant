import React, { useEffect } from 'react';
import confetti from 'canvas-confetti';
import { SessionEvaluation } from '../types';
import { Award, CheckCircle, AlertTriangle, X, Sparkles, TrendingUp, BookOpen } from 'lucide-react';

interface ScorecardModalProps {
  evaluation: SessionEvaluation | null;
  isOpen: boolean;
  onClose: () => void;
  onNewInterview: () => void;
}

export const ScorecardModal: React.FC<ScorecardModalProps> = ({
  evaluation,
  isOpen,
  onClose,
  onNewInterview,
}) => {
  useEffect(() => {
    if (isOpen && evaluation && evaluation.overall_score >= 80) {
      confetti({
        particleCount: 80,
        spread: 60,
        origin: { y: 0.6 },
      });
    }
  }, [isOpen, evaluation]);

  if (!isOpen || !evaluation) return null;

  const getGradeColor = (grade: string) => {
    switch (grade.toUpperCase()) {
      case 'A+':
      case 'A':
        return 'text-emerald-400 border-emerald-500 bg-emerald-950/60 shadow-emerald-500/20';
      case 'B':
        return 'text-cyan-400 border-cyan-500 bg-cyan-950/60 shadow-cyan-500/20';
      case 'C':
        return 'text-amber-400 border-amber-500 bg-amber-950/60 shadow-amber-500/20';
      default:
        return 'text-rose-400 border-rose-500 bg-rose-950/60 shadow-rose-500/20';
    }
  };

  return (
    <div className="fixed inset-0 z-50 bg-black/80 backdrop-blur-md flex items-center justify-center p-4 overflow-y-auto">
      <div className="bg-[#0f172a] border border-slate-800 rounded-3xl w-full max-w-2xl p-6 sm:p-8 shadow-2xl relative my-8 animate-in fade-in zoom-in-95">
        <button
          onClick={onClose}
          className="absolute top-5 right-5 p-1.5 rounded-xl text-slate-400 hover:text-white hover:bg-slate-800 transition"
        >
          <X className="w-5 h-5" />
        </button>

        {/* Header Ribbon */}
        <div className="flex items-center gap-3 mb-6">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-amber-400 to-orange-500 flex items-center justify-center shadow-lg shadow-amber-500/20">
            <Award className="w-6 h-6 text-slate-950 stroke-[2.2]" />
          </div>
          <div>
            <h2 className="text-xl font-extrabold text-white">Interview Evaluation Scorecard</h2>
            <p className="text-xs text-slate-400">Comprehensive AI Bar Raiser Assessment</p>
          </div>
        </div>

        {/* Score & Grade Banner */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-6">
          {/* Grade Card */}
          <div className={`p-4 rounded-2xl border-2 flex flex-col items-center justify-center shadow-lg ${getGradeColor(evaluation.grade)}`}>
            <span className="text-[10px] font-mono font-bold tracking-widest uppercase">OVERALL GRADE</span>
            <span className="text-4xl font-extrabold my-1">{evaluation.grade}</span>
            <span className="text-xs font-mono">{evaluation.overall_score.toFixed(0)} / 100 Score</span>
          </div>

          {/* Sub-Scores Grid */}
          <div className="sm:col-span-2 grid grid-cols-3 gap-2 bg-slate-900/90 border border-slate-800 rounded-2xl p-3">
            <div className="text-center p-2 rounded-xl bg-slate-950/60">
              <span className="text-[10px] font-mono text-slate-400 block">TECHNICAL</span>
              <span className="text-lg font-bold text-emerald-400">{evaluation.technical_score.toFixed(0)}%</span>
            </div>
            <div className="text-center p-2 rounded-xl bg-slate-950/60">
              <span className="text-[10px] font-mono text-slate-400 block">COMMUNICATION</span>
              <span className="text-lg font-bold text-cyan-400">{evaluation.communication_score.toFixed(0)}%</span>
            </div>
            <div className="text-center p-2 rounded-xl bg-slate-950/60">
              <span className="text-[10px] font-mono text-slate-400 block">PROBLEM SOLVING</span>
              <span className="text-lg font-bold text-teal-400">{evaluation.problem_solving_score.toFixed(0)}%</span>
            </div>
          </div>
        </div>

        {/* Executive Summary */}
        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-4 mb-6">
          <h3 className="text-xs font-bold text-slate-300 mb-1.5 uppercase font-mono flex items-center gap-1.5">
            <Sparkles className="w-3.5 h-3.5 text-emerald-400" />
            <span>Executive Summary</span>
          </h3>
          <p className="text-xs sm:text-sm text-slate-300 leading-relaxed font-sans">{evaluation.summary}</p>
        </div>

        {/* Strengths and Improvements Columns */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mb-6">
          {/* Key Strengths */}
          <div className="bg-emerald-950/30 border border-emerald-900/60 rounded-2xl p-4">
            <h4 className="text-xs font-bold text-emerald-400 mb-2.5 flex items-center gap-1.5 font-mono">
              <CheckCircle className="w-4 h-4" />
              <span>KEY STRENGTHS</span>
            </h4>
            <ul className="space-y-2 text-xs text-slate-300">
              {evaluation.strengths.map((s, idx) => (
                <li key={idx} className="flex items-start gap-1.5">
                  <span className="text-emerald-400 font-bold">•</span>
                  <span>{s}</span>
                </li>
              ))}
            </ul>
          </div>

          {/* Areas for Improvement */}
          <div className="bg-amber-950/30 border border-amber-900/60 rounded-2xl p-4">
            <h4 className="text-xs font-bold text-amber-400 mb-2.5 flex items-center gap-1.5 font-mono">
              <TrendingUp className="w-4 h-4" />
              <span>ACTIONABLE IMPROVEMENTS</span>
            </h4>
            <ul className="space-y-2 text-xs text-slate-300">
              {evaluation.improvements.map((imp, idx) => (
                <li key={idx} className="flex items-start gap-1.5">
                  <span className="text-amber-400 font-bold">•</span>
                  <span>{imp}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>

        {/* Modal Action Buttons */}
        <div className="flex flex-col sm:flex-row gap-3 pt-2">
          <button
            onClick={() => {
              onClose();
              onNewInterview();
            }}
            className="flex-1 py-3 px-4 rounded-xl bg-gradient-to-r from-emerald-500 via-teal-500 to-cyan-500 text-white font-bold text-xs sm:text-sm shadow-lg shadow-emerald-500/25 transition hover:scale-[1.01]"
          >
            Start Another Technical Interview
          </button>
          <button
            onClick={onClose}
            className="py-3 px-6 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold border border-slate-700 transition"
          >
            Review Transcript
          </button>
        </div>
      </div>
    </div>
  );
};
