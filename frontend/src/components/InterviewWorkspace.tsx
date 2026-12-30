import React, { useState, useRef, useEffect } from 'react';
import { ChatMessage, InterviewSession, RAGSource } from '../types';
import {
  Bot,
  User,
  Send,
  Code2,
  BookOpen,
  Volume2,
  VolumeX,
  Sparkles,
  Award,
  Copy,
  Check,
  Play,
  RotateCcw,
  Layers,
  ChevronRight,
  HelpCircle,
  FileCode
} from 'lucide-react';

interface InterviewWorkspaceProps {
  session: InterviewSession;
  onSendMessage: (content: string, codeSnippet?: string, language?: string) => Promise<void>;
  onEndInterview: () => Promise<void>;
  isLoading: boolean;
}

const STARTER_CODE: Record<string, string> = {
  python: `# Write your solution or scratchpad code below
def solve(params):
    # TODO: Implement optimal solution
    pass
`,
  javascript: `// Write your solution or scratchpad code below
function solve(params) {
  // TODO: Implement optimal solution
}
`,
  cpp: `// Write your solution or scratchpad code below
#include <iostream>
#include <vector>
using namespace std;

int main() {
    // TODO: Implement solution
    return 0;
}
`,
  java: `// Write your solution or scratchpad code below
public class Solution {
    public void solve() {
        // TODO: Implement solution
    }
}
`,
  sql: `-- Write your SQL queries and schema design below
SELECT 
    user_id, COUNT(*) as total_orders
FROM orders
GROUP BY user_id
HAVING COUNT(*) > 5;
`,
};

export const InterviewWorkspace: React.FC<InterviewWorkspaceProps> = ({
  session,
  onSendMessage,
  onEndInterview,
  isLoading,
}) => {
  const [inputText, setInputText] = useState('');
  const [codeSnippet, setCodeSnippet] = useState(STARTER_CODE.python);
  const [selectedLanguage, setSelectedLanguage] = useState('python');
  const [activeRightTab, setActiveRightTab] = useState<'code' | 'rag'>('code');
  const [activeRAGSources, setActiveRAGSources] = useState<RAGSource[]>([]);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [copiedId, setCopiedId] = useState<string | null>(null);

  const messagesEndRef = useRef<HTMLDivElement>(null);
  const messages = session.messages || [];

  // Auto-scroll messages
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    // Update active RAG sources from latest AI message
    if (messages.length > 0) {
      const lastAiMsg = [...messages].reverse().find((m) => m.role === 'ai' && m.rag_sources && m.rag_sources.length > 0);
      if (lastAiMsg && lastAiMsg.rag_sources) {
        setActiveRAGSources(lastAiMsg.rag_sources);
      }
    }
  }, [messages.length]);

  const handleSend = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if ((!inputText.trim() && !codeSnippet.trim()) || isLoading) return;

    const messageText = inputText.trim() || 'Please review my code implementation attached in the scratchpad.';
    const snippetToSend = codeSnippet.trim() !== STARTER_CODE[selectedLanguage].trim() ? codeSnippet : undefined;

    setInputText('');
    await onSendMessage(messageText, snippetToSend, selectedLanguage);
  };

  const handleLanguageChange = (lang: string) => {
    setSelectedLanguage(lang);
    setCodeSnippet(STARTER_CODE[lang] || '');
  };

  const handleSpeak = (text: string) => {
    if (!('speechSynthesis' in window)) return;
    if (isSpeaking) {
      window.speechSynthesis.cancel();
      setIsSpeaking(false);
      return;
    }
    const cleanText = text.replace(/```[\s\S]*?```/g, 'Code block omitted.').replace(/[#*_]/g, '');
    const utterance = new SpeechSynthesisUtterance(cleanText);
    utterance.rate = 1.0;
    utterance.onend = () => setIsSpeaking(false);
    utterance.onerror = () => setIsSpeaking(false);
    setIsSpeaking(true);
    window.speechSynthesis.speak(utterance);
  };

  const handleCopy = (id: string, text: string) => {
    navigator.clipboard.writeText(text);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 2000);
  };

  return (
    <div className="flex flex-col h-[calc(100vh-65px)] bg-[#0b0f19] text-slate-100 overflow-hidden select-none">
      {/* Session Top Bar */}
      <div className="bg-[#0f172a] border-b border-slate-800 px-4 py-2.5 flex items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <span className="px-2.5 py-1 rounded-md bg-emerald-950 text-emerald-300 border border-emerald-800 font-bold font-mono text-xs uppercase">
            {session.topic}
          </span>
          <span className="text-xs font-semibold text-slate-300">{session.title}</span>
          <span className="text-xs text-slate-400 font-mono hidden sm:inline">
            • Level: <strong className="text-slate-200">{session.difficulty}</strong>
          </span>
          <span className="text-xs text-slate-400 font-mono hidden md:inline">
            • Mode: <strong className="text-teal-400">{session.mode.replace('_', ' ')}</strong>
          </span>
        </div>

        <div className="flex items-center gap-3">
          {session.status !== 'COMPLETED' ? (
            <button
              onClick={onEndInterview}
              disabled={isLoading}
              className="flex items-center gap-1.5 px-3 py-1.5 bg-rose-600 hover:bg-rose-500 text-white rounded-lg text-xs font-semibold shadow-md shadow-rose-600/30 transition disabled:opacity-50"
            >
              <Award className="w-3.5 h-3.5" />
              <span>End & Generate Scorecard</span>
            </button>
          ) : (
            <span className="px-3 py-1 bg-emerald-950 text-emerald-300 border border-emerald-800 rounded-lg text-xs font-bold font-mono">
              SESSION COMPLETED
            </span>
          )}
        </div>
      </div>

      {/* Main Split Grid */}
      <div className="flex-1 grid grid-cols-1 lg:grid-cols-12 overflow-hidden">
        {/* Left Column: AI Interviewer Chat Stream (7 cols) */}
        <div className="lg:col-span-7 flex flex-col h-full border-r border-slate-800 bg-[#0b0f19]">
          {/* Messages Scroll Area */}
          <div className="flex-1 overflow-y-auto p-4 space-y-4">
            {messages.map((msg) => {
              const isAi = msg.role === 'ai';

              return (
                <div
                  key={msg.id}
                  className={`flex gap-3 text-xs sm:text-sm leading-relaxed ${
                    isAi ? 'bg-[#0f172a]/90 border border-slate-800/90 rounded-2xl p-4' : 'bg-emerald-950/40 border border-emerald-800/40 rounded-2xl p-4 ml-6'
                  }`}
                >
                  <div
                    className={`w-8 h-8 rounded-xl flex items-center justify-center flex-shrink-0 shadow-md ${
                      isAi
                        ? 'bg-gradient-to-tr from-emerald-500 to-teal-500 text-white'
                        : 'bg-slate-700 text-slate-200'
                    }`}
                  >
                    {isAi ? <Bot className="w-4 h-4" /> : <User className="w-4 h-4" />}
                  </div>

                  <div className="flex-1 overflow-hidden">
                    <div className="flex items-center justify-between mb-1.5">
                      <span className="font-bold text-xs text-slate-300">
                        {isAi ? 'AI Technical Interviewer' : 'Candidate'}
                      </span>

                      {isAi && (
                        <div className="flex items-center gap-1.5 text-slate-400">
                          <button
                            onClick={() => handleSpeak(msg.content)}
                            className="p-1 hover:text-white rounded hover:bg-slate-800 transition"
                            title="Read question aloud"
                          >
                            {isSpeaking ? <VolumeX className="w-3.5 h-3.5 text-emerald-400" /> : <Volume2 className="w-3.5 h-3.5" />}
                          </button>
                          <button
                            onClick={() => handleCopy(msg.id, msg.content)}
                            className="p-1 hover:text-white rounded hover:bg-slate-800 transition"
                            title="Copy message"
                          >
                            {copiedId === msg.id ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
                          </button>
                        </div>
                      )}
                    </div>

                    {/* Message Body */}
                    <div className="text-slate-200 whitespace-pre-wrap font-sans text-xs sm:text-sm leading-relaxed space-y-2">
                      {msg.content}
                    </div>

                    {/* Attached Code Snippet if present */}
                    {msg.code_snippet && (
                      <div className="mt-3 rounded-xl bg-slate-950 border border-slate-800 overflow-hidden font-mono text-xs">
                        <div className="bg-slate-900 px-3 py-1 border-b border-slate-800 text-[10px] text-slate-400 font-semibold flex justify-between items-center">
                          <span>{msg.language?.toUpperCase() || 'CODE SUBMISSION'}</span>
                        </div>
                        <pre className="p-3 text-emerald-300 overflow-x-auto">
                          <code>{msg.code_snippet}</code>
                        </pre>
                      </div>
                    )}

                    {/* RAG Retrieved Ground-Truth Badge */}
                    {isAi && msg.rag_sources && msg.rag_sources.length > 0 && (
                      <div className="mt-3 pt-2.5 border-t border-slate-800/80 flex items-center justify-between text-[11px] text-slate-400 font-mono">
                        <span className="flex items-center gap-1 text-cyan-400">
                          <BookOpen className="w-3 h-3" />
                          <span>RAG Knowledge Active ({msg.rag_sources.length} Context Chunks)</span>
                        </span>
                        <button
                          onClick={() => setActiveRightTab('rag')}
                          className="text-emerald-400 hover:underline flex items-center gap-0.5"
                        >
                          <span>Inspect Sources</span>
                          <ChevronRight className="w-3 h-3" />
                        </button>
                      </div>
                    )}
                  </div>
                </div>
              );
            })}

            {isLoading && (
              <div className="flex gap-3 bg-[#0f172a] border border-slate-800 rounded-2xl p-4 animate-pulse">
                <div className="w-8 h-8 rounded-xl bg-emerald-600/30 flex items-center justify-center">
                  <Bot className="w-4 h-4 text-emerald-400" />
                </div>
                <div className="flex-1 space-y-2 py-1">
                  <div className="h-3 bg-slate-700 rounded w-1/3"></div>
                  <div className="h-3 bg-slate-800 rounded w-5/6"></div>
                  <div className="h-3 bg-slate-800 rounded w-2/3"></div>
                </div>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>

          {/* Candidate Response Input Bar */}
          {session.status !== 'COMPLETED' ? (
            <form onSubmit={handleSend} className="p-3 border-t border-slate-800 bg-[#0f172a]">
              <div className="flex gap-2">
                <textarea
                  rows={2}
                  value={inputText}
                  onChange={(e) => setInputText(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' && !e.shiftKey) {
                      e.preventDefault();
                      handleSend();
                    }
                  }}
                  placeholder="Type your explanation or technical reasoning... (Press Enter to send, Shift+Enter for newline)"
                  className="flex-1 bg-slate-900 border border-slate-700/80 rounded-xl px-3 py-2 text-xs sm:text-sm text-white focus:outline-none focus:border-emerald-500 resize-none font-sans"
                />
                <button
                  type="submit"
                  disabled={isLoading || (!inputText.trim() && !codeSnippet.trim())}
                  className="px-4 bg-emerald-600 hover:bg-emerald-500 text-white rounded-xl flex items-center justify-center font-bold text-xs shadow-lg shadow-emerald-600/30 transition disabled:opacity-40"
                >
                  <Send className="w-4 h-4" />
                </button>
              </div>
            </form>
          ) : (
            <div className="p-4 border-t border-slate-800 bg-[#0f172a] text-center text-xs text-slate-400 font-mono">
              Interview has concluded. Review your scorecard above or start a new session!
            </div>
          )}
        </div>

        {/* Right Column: Code & SQL Scratchpad + RAG Context Inspector (5 cols) */}
        <div className="lg:col-span-5 flex flex-col h-full bg-[#0d1322]">
          {/* Tabs */}
          <div className="flex items-center justify-between border-b border-slate-800 px-3 py-2 bg-[#0f172a]">
            <div className="flex gap-2">
              <button
                onClick={() => setActiveRightTab('code')}
                className={`flex items-center gap-1.5 px-3 py-1 rounded-lg text-xs font-semibold transition ${
                  activeRightTab === 'code'
                    ? 'bg-emerald-600 text-white shadow'
                    : 'text-slate-400 hover:text-slate-200'
                }`}
              >
                <FileCode className="w-3.5 h-3.5" />
                <span>Code & SQL Scratchpad</span>
              </button>

              <button
                onClick={() => setActiveRightTab('rag')}
                className={`flex items-center gap-1.5 px-3 py-1 rounded-lg text-xs font-semibold transition ${
                  activeRightTab === 'rag'
                    ? 'bg-cyan-600 text-white shadow'
                    : 'text-slate-400 hover:text-slate-200'
                }`}
              >
                <BookOpen className="w-3.5 h-3.5" />
                <span>RAG Sources ({activeRAGSources.length})</span>
              </button>
            </div>

            {activeRightTab === 'code' && (
              <div className="flex items-center gap-2">
                <select
                  value={selectedLanguage}
                  onChange={(e) => handleLanguageChange(e.target.value)}
                  className="bg-slate-900 border border-slate-700 text-slate-200 text-xs rounded px-2 py-1 focus:outline-none font-mono"
                >
                  <option value="python">Python</option>
                  <option value="javascript">JavaScript</option>
                  <option value="cpp">C++</option>
                  <option value="java">Java</option>
                  <option value="sql">SQL</option>
                </select>
                <button
                  onClick={() => setCodeSnippet(STARTER_CODE[selectedLanguage])}
                  title="Reset Scratchpad"
                  className="p-1 text-slate-400 hover:text-white rounded hover:bg-slate-800 transition"
                >
                  <RotateCcw className="w-3.5 h-3.5" />
                </button>
              </div>
            )}
          </div>

          {/* Right Pane Body */}
          <div className="flex-1 overflow-hidden p-3 flex flex-col">
            {activeRightTab === 'code' ? (
              <div className="flex-1 flex flex-col bg-slate-950 border border-slate-800 rounded-xl overflow-hidden shadow-inner">
                <div className="px-3 py-1.5 bg-slate-900 border-b border-slate-800 text-[10px] text-slate-400 font-mono flex justify-between items-center">
                  <span>SCRATCHPAD ({selectedLanguage.toUpperCase()})</span>
                  <span>Auto-saved</span>
                </div>
                <textarea
                  value={codeSnippet}
                  onChange={(e) => setCodeSnippet(e.target.value)}
                  className="flex-1 w-full bg-slate-950 p-3 text-xs font-mono text-emerald-300 focus:outline-none resize-none leading-relaxed"
                  spellCheck={false}
                />
                <div className="p-2.5 bg-slate-900/80 border-t border-slate-800 flex justify-between items-center text-xs">
                  <span className="text-[11px] text-slate-400 font-mono">
                    Press send to submit code with answer
                  </span>
                  <button
                    onClick={() => handleSend()}
                    disabled={isLoading}
                    className="px-3 py-1 bg-emerald-600 hover:bg-emerald-500 text-slate-950 font-bold rounded-lg text-xs font-mono transition shadow"
                  >
                    Submit Code
                  </button>
                </div>
              </div>
            ) : (
              /* RAG Context Inspector */
              <div className="flex-1 overflow-y-auto space-y-3 font-mono text-xs">
                {activeRAGSources.length === 0 ? (
                  <div className="text-center py-10 text-slate-400">
                    <BookOpen className="w-8 h-8 mx-auto text-slate-400 mb-2 opacity-50" />
                    <p>No active RAG context loaded yet.</p>
                    <p className="text-[11px] text-slate-400 mt-1">
                      Context is dynamically retrieved from FAISS as you answer questions.
                    </p>
                  </div>
                ) : (
                  activeRAGSources.map((src, idx) => (
                    <div
                      key={idx}
                      className="bg-slate-900/90 border border-slate-800 rounded-xl p-3.5 space-y-2 shadow-md"
                    >
                      <div className="flex items-center justify-between text-[10px] font-bold">
                        <span className="px-2 py-0.5 rounded bg-cyan-950 text-cyan-300 border border-cyan-800 uppercase">
                          {src.topic}
                        </span>
                        <span className="text-slate-400 font-normal truncate max-w-[200px]">
                          {src.source}
                        </span>
                      </div>
                      <p className="text-slate-300 text-xs leading-relaxed font-sans">
                        {src.content}
                      </p>
                    </div>
                  ))
                )}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
