import React, { useState } from 'react';
import { Topic, Difficulty, Mode } from '../types';
import { Code2, Database, Box, Cpu, Network, Sparkles, ArrowRight, ShieldCheck, BookOpen, Flame, HelpCircle } from 'lucide-react';

interface DashboardProps {
  onStartInterview: (topic: Topic, difficulty: Difficulty, mode: Mode) => void;
}

const TOPICS = [
  {
    id: 'DSA' as Topic,
    name: 'Data Structures & Algorithms',
    description: 'Dynamic Programming, Graph traversals (BFS/DFS), Trees, Heaps, Sliding Window & Big-O analysis.',
    icon: Code2,
    accent: 'from-blue-500 to-cyan-400',
    border: 'border-cyan-500/30 group-hover:border-cyan-500',
    bgBadge: 'bg-cyan-950/80 text-cyan-300 border-cyan-800',
    tags: ['Algorithms', 'Graphs', 'DP', 'Complexity'],
  },
  {
    id: 'DBMS' as Topic,
    name: 'Database Management Systems',
    description: 'ACID guarantees, B+ Tree indexing, Concurrency & Isolation levels, Normalization (BCNF), and SQL optimization.',
    icon: Database,
    accent: 'from-emerald-500 to-teal-400',
    border: 'border-emerald-500/30 group-hover:border-emerald-500',
    bgBadge: 'bg-emerald-950/80 text-emerald-300 border-emerald-800',
    tags: ['B+ Trees', 'ACID', 'MVCC', 'Sharding'],
  },
  {
    id: 'OOP' as Topic,
    name: 'Object-Oriented Programming',
    description: '4 Pillars, SOLID design principles, GoF design patterns (Factory, Strategy, Observer), and clean modular architecture.',
    icon: Box,
    accent: 'from-purple-500 to-indigo-400',
    border: 'border-purple-500/30 group-hover:border-purple-500',
    bgBadge: 'bg-purple-950/80 text-purple-300 border-purple-800',
    tags: ['SOLID', 'Polymorphism', 'Design Patterns'],
  },
  {
    id: 'OS' as Topic,
    name: 'Operating Systems',
    description: 'Process vs Thread memory layout, CPU scheduling, Virtual Memory & Page Faults, Mutex/Semaphore & Deadlocks.',
    icon: Cpu,
    accent: 'from-amber-500 to-orange-400',
    border: 'border-amber-500/30 group-hover:border-amber-500',
    bgBadge: 'bg-amber-950/80 text-amber-300 border-amber-800',
    tags: ['Virtual Memory', 'Deadlocks', 'Threads', 'IPC'],
  },
  {
    id: 'NETWORKS' as Topic,
    name: 'Computer Networks',
    description: 'OSI/TCP-IP models, TCP 3-way handshake & flow control, DNS hierarchy, HTTP/1/2/3 (QUIC), and WebSockets.',
    icon: Network,
    accent: 'from-rose-500 to-pink-400',
    border: 'border-rose-500/30 group-hover:border-rose-500',
    bgBadge: 'bg-rose-950/80 text-rose-300 border-rose-800',
    tags: ['TCP/IP', 'HTTP/3', 'DNS', 'TLS/SSL'],
  },
];

export const Dashboard: React.FC<DashboardProps> = ({ onStartInterview }) => {
  const [selectedTopic, setSelectedTopic] = useState<Topic>('DSA');
  const [difficulty, setDifficulty] = useState<Difficulty>('MID');
  const [mode, setMode] = useState<Mode>('MOCK_INTERVIEW');

  return (
    <div className="max-w-6xl mx-auto px-4 py-8 select-none">
      {/* Hero Banner */}
      <div className="text-center max-w-3xl mx-auto mb-10">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-indigo-950/80 border border-indigo-800/60 text-indigo-300 text-xs font-semibold mb-4">
          <Sparkles className="w-3.5 h-3.5 text-indigo-400 animate-pulse" />
          <span>LangChain + FAISS Retrieval-Augmented Generation</span>
        </div>
        <h1 className="text-3xl sm:text-4xl font-extrabold text-white tracking-tight leading-tight">
          Master Your Next <span className="bg-gradient-to-r from-indigo-400 via-purple-300 to-pink-400 bg-clip-text text-transparent">Technical Interview</span>
        </h1>
        <p className="text-sm sm:text-base text-slate-400 mt-3 leading-relaxed">
          Simulate realistic coding and systems interviews with an AI Bar Raiser backed by a vectorized knowledge base in DSA, DBMS, OOP, OS, and Networks.
        </p>
      </div>

      {/* 1. Topic Selection Grid */}
      <div className="mb-8">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-base font-bold text-slate-200 flex items-center gap-2">
            <Flame className="w-4 h-4 text-amber-400" />
            <span>1. Choose Technical Subject</span>
          </h2>
          <span className="text-xs text-slate-400 font-mono">5 Core Subjects</span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {TOPICS.map((t) => {
            const Icon = t.icon;
            const isSelected = selectedTopic === t.id;

            return (
              <div
                key={t.id}
                onClick={() => setSelectedTopic(t.id)}
                className={`relative p-5 rounded-2xl bg-[#0f172a] border-2 transition cursor-pointer group flex flex-col justify-between ${
                  isSelected
                    ? 'border-indigo-500 bg-slate-900/90 shadow-xl shadow-indigo-500/10'
                    : 'border-slate-800/80 hover:border-slate-700 hover:bg-slate-900/40'
                }`}
              >
                <div>
                  <div className="flex items-center justify-between mb-3">
                    <div className={`w-10 h-10 rounded-xl bg-gradient-to-tr ${t.accent} flex items-center justify-center shadow-md`}>
                      <Icon className="w-5 h-5 text-slate-950 stroke-[2.2]" />
                    </div>
                    {isSelected && (
                      <span className="flex items-center gap-1 text-[11px] font-bold font-mono text-indigo-400 px-2 py-0.5 rounded-full bg-indigo-950 border border-indigo-800">
                        <ShieldCheck className="w-3.5 h-3.5" /> SELECTED
                      </span>
                    )}
                  </div>

                  <h3 className="text-base font-bold text-white mb-1.5">{t.name}</h3>
                  <p className="text-xs text-slate-400 leading-relaxed mb-4">{t.description}</p>
                </div>

                <div className="flex flex-wrap gap-1.5 pt-3 border-t border-slate-800/60">
                  {t.tags.map((tag) => (
                    <span
                      key={tag}
                      className="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700/50"
                    >
                      {tag}
                    </span>
                  ))}
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* 2. Experience Level & Interview Mode Controls */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
        {/* Difficulty Selector */}
        <div className="bg-[#0f172a] p-5 rounded-2xl border border-slate-800">
          <h3 className="text-sm font-bold text-slate-200 mb-3 flex items-center gap-2">
            <span className="w-5 h-5 rounded-full bg-indigo-600/30 text-indigo-400 text-xs flex items-center justify-center font-mono">2</span>
            <span>Target Experience Level</span>
          </h3>
          <div className="grid grid-cols-3 gap-2">
            {(['JUNIOR', 'MID', 'SENIOR'] as Difficulty[]).map((d) => (
              <button
                key={d}
                type="button"
                onClick={() => setDifficulty(d)}
                className={`py-2.5 px-3 rounded-xl text-xs font-bold font-mono tracking-wide transition ${
                  difficulty === d
                    ? 'bg-indigo-600 text-white shadow-lg shadow-indigo-600/30'
                    : 'bg-slate-900 text-slate-400 hover:text-slate-200 border border-slate-800'
                }`}
              >
                {d}
              </button>
            ))}
          </div>
          <p className="text-[11px] text-slate-400 mt-2.5">
            {difficulty === 'JUNIOR' && 'Covers core fundamentals, syntax, standard implementations, and basic complexity.'}
            {difficulty === 'MID' && 'Focuses on optimal data structures, edge cases, trade-offs, and practical design patterns.'}
            {difficulty === 'SENIOR' && 'Evaluates architectural depth, distributed considerations, concurrency, and high-load bottlenecks.'}
          </p>
        </div>

        {/* Mode Selector */}
        <div className="bg-[#0f172a] p-5 rounded-2xl border border-slate-800">
          <h3 className="text-sm font-bold text-slate-200 mb-3 flex items-center gap-2">
            <span className="w-5 h-5 rounded-full bg-purple-600/30 text-purple-400 text-xs flex items-center justify-center font-mono">3</span>
            <span>Session Mode</span>
          </h3>
          <div className="grid grid-cols-2 gap-2">
            <button
              type="button"
              onClick={() => setMode('MOCK_INTERVIEW')}
              className={`p-3 rounded-xl text-left border transition ${
                mode === 'MOCK_INTERVIEW'
                  ? 'bg-purple-950/40 border-purple-500 text-white shadow-lg shadow-purple-500/10'
                  : 'bg-slate-900 border-slate-800 text-slate-400 hover:text-slate-200'
              }`}
            >
              <div className="text-xs font-bold text-purple-300 mb-0.5">Mock Interview</div>
              <div className="text-[10px] text-slate-400">Strict Bar Raiser with follow-up probing & scorecard.</div>
            </button>

            <button
              type="button"
              onClick={() => setMode('STUDY_PRACTICE')}
              className={`p-3 rounded-xl text-left border transition ${
                mode === 'STUDY_PRACTICE'
                  ? 'bg-cyan-950/40 border-cyan-500 text-white shadow-lg shadow-cyan-500/10'
                  : 'bg-slate-900 border-slate-800 text-slate-400 hover:text-slate-200'
              }`}
            >
              <div className="text-xs font-bold text-cyan-300 mb-0.5">Study & Practice</div>
              <div className="text-[10px] text-slate-400">Supportive tutor mode with hints and concept explanations.</div>
            </button>
          </div>
        </div>
      </div>

      {/* Launch Action Banner */}
      <div className="flex justify-center">
        <button
          onClick={() => onStartInterview(selectedTopic, difficulty, mode)}
          className="py-4 px-10 rounded-2xl bg-gradient-to-r from-indigo-500 via-purple-500 to-pink-500 hover:from-indigo-600 hover:to-pink-600 text-white font-extrabold text-sm sm:text-base tracking-wide flex items-center gap-3 shadow-xl shadow-indigo-500/25 transition transform hover:scale-[1.02] active:scale-98"
        >
          <Sparkles className="w-5 h-5" />
          <span>Launch {selectedTopic} Interview Session</span>
          <ArrowRight className="w-5 h-5" />
        </button>
      </div>
    </div>
  );
};
