import React from 'react';
import { useAuth } from '../context/AuthContext';
import { Sparkles, Bot, History, BookOpen, User, LogOut, Code2, ShieldAlert } from 'lucide-react';

interface NavbarProps {
  onOpenHistory: () => void;
  onOpenDocs: () => void;
  onNewInterview: () => void;
  onOpenAuth: () => void;
  activeSessionTopic?: string;
}

export const Navbar: React.FC<NavbarProps> = ({
  onOpenHistory,
  onOpenDocs,
  onNewInterview,
  onOpenAuth,
  activeSessionTopic,
}) => {
  const { user, logout } = useAuth();

  return (
    <nav className="bg-[#0f172a] border-b border-slate-800 px-4 py-2.5 flex items-center justify-between gap-4 select-none sticky top-0 z-40">
      {/* Brand Title */}
      <div className="flex items-center gap-3 cursor-pointer" onClick={onNewInterview}>
        <div className="w-8 h-8 rounded-lg bg-gradient-to-tr from-emerald-500 via-teal-500 to-cyan-500 flex items-center justify-center shadow-lg shadow-emerald-500/20">
          <Bot className="w-5 h-5 text-white" />
        </div>
        <div>
          <div className="flex items-center gap-2">
            <span className="font-extrabold text-base tracking-wide bg-gradient-to-r from-emerald-400 via-teal-300 to-cyan-400 bg-clip-text text-transparent">
              AI INTERVIEW ASSISTANT
            </span>
            <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-emerald-950 text-emerald-400 border border-emerald-800 font-bold uppercase">
              RAG ENGINE
            </span>
          </div>
          <div className="text-[11px] text-slate-400 font-mono">
            {activeSessionTopic ? `Active: ${activeSessionTopic} Mock Session` : 'CS Core Technical Preparation'}
          </div>
        </div>
      </div>

      {/* Navigation Actions */}
      <div className="flex items-center gap-2 sm:gap-3">
        {user ? (
          <>
            <button
              onClick={onNewInterview}
              className="flex items-center gap-1.5 px-3 py-1.5 bg-emerald-600 hover:bg-emerald-500 text-white rounded-lg text-xs font-semibold shadow-md shadow-emerald-600/30 transition"
            >
              <Sparkles className="w-3.5 h-3.5" />
              <span className="hidden sm:inline">New Interview</span>
            </button>

            <button
              onClick={onOpenDocs}
              className="flex items-center gap-1.5 px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 rounded-lg text-xs font-medium transition"
              title="Upload PDFs & manage RAG knowledge"
            >
              <BookOpen className="w-3.5 h-3.5 text-cyan-400" />
              <span className="hidden md:inline">Knowledge Base</span>
            </button>

            <button
              onClick={onOpenHistory}
              className="flex items-center gap-1.5 px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 rounded-lg text-xs font-medium transition"
            >
              <History className="w-3.5 h-3.5 text-amber-400" />
              <span className="hidden md:inline">History</span>
            </button>

            {/* User Profile Pill */}
            <div className="flex items-center gap-2 pl-2 border-l border-slate-700">
              <div className="hidden sm:flex flex-col text-right">
                <span className="text-xs font-semibold text-slate-200">{user.full_name}</span>
                <span className="text-[10px] text-slate-400">{user.email}</span>
              </div>
              <button
                onClick={logout}
                title="Log Out"
                className="p-1.5 rounded-lg bg-slate-800 hover:bg-rose-950 text-slate-400 hover:text-rose-400 border border-slate-700 transition"
              >
                <LogOut className="w-4 h-4" />
              </button>
            </div>
          </>
        ) : (
          <button
            onClick={onOpenAuth}
            className="flex items-center gap-1.5 px-4 py-1.5 bg-emerald-600 hover:bg-emerald-500 text-white rounded-lg text-xs font-semibold shadow-md shadow-emerald-600/30 transition"
          >
            <User className="w-3.5 h-3.5" />
            <span>Sign In / Demo</span>
          </button>
        )}
      </div>
    </nav>
  );
};
