import React, { useState, useEffect } from 'react';
import { DocumentItem, Topic } from '../types';
import { api } from '../services/api';
import { BookOpen, Upload, Trash2, X, FileText, CheckCircle2, AlertCircle, Sparkles } from 'lucide-react';

interface DocumentManagerProps {
  isOpen: boolean;
  onClose: () => void;
}

export const DocumentManager: React.FC<DocumentManagerProps> = ({ isOpen, onClose }) => {
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [selectedTopic, setSelectedTopic] = useState<Topic>('DSA');
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  useEffect(() => {
    if (isOpen) {
      loadDocuments();
    }
  }, [isOpen]);

  const loadDocuments = async () => {
    try {
      const docs = await api.listDocuments();
      setDocuments(docs);
    } catch (e) {
      console.error('Failed to load documents:', e);
    }
  };

  if (!isOpen) return null;

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedFile) return;

    setIsUploading(true);
    setErrorMsg(null);
    setSuccessMsg(null);

    try {
      const res = await api.uploadDocument(selectedFile, selectedTopic);
      setSuccessMsg(res.message || 'Document indexed successfully into FAISS!');
      setSelectedFile(null);
      await loadDocuments();
    } catch (err: any) {
      setErrorMsg(err.message || 'Upload failed');
    } finally {
      setIsUploading(false);
    }
  };

  const handleDelete = async (id: string) => {
    try {
      await api.deleteDocument(id);
      await loadDocuments();
    } catch (e) {
      console.error('Failed to delete document:', e);
    }
  };

  return (
    <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4">
      <div className="bg-[#0f172a] border border-slate-800 rounded-3xl w-full max-w-2xl p-6 sm:p-7 shadow-2xl relative max-h-[85vh] flex flex-col animate-in fade-in zoom-in-95">
        <button
          onClick={onClose}
          className="absolute top-5 right-5 p-1.5 rounded-xl text-slate-400 hover:text-white hover:bg-slate-800 transition"
        >
          <X className="w-5 h-5" />
        </button>

        {/* Header */}
        <div className="flex items-center gap-3 mb-5">
          <div className="w-10 h-10 rounded-xl bg-cyan-500/20 text-cyan-400 border border-cyan-500/40 flex items-center justify-center">
            <BookOpen className="w-5 h-5" />
          </div>
          <div>
            <h2 className="text-xl font-bold text-white">Knowledge Base & Study Material</h2>
            <p className="text-xs text-slate-400">Upload custom PDFs/notes to dynamically expand the FAISS RAG index</p>
          </div>
        </div>

        {/* Upload Box */}
        <form onSubmit={handleUpload} className="bg-slate-900 border border-slate-800 rounded-2xl p-4 mb-5">
          <div className="flex flex-col sm:flex-row gap-3 items-center justify-between mb-3">
            <div className="flex items-center gap-2 w-full sm:w-auto">
              <label className="text-xs font-semibold text-slate-300">Assign Subject:</label>
              <select
                value={selectedTopic}
                onChange={(e) => setSelectedTopic(e.target.value as Topic)}
                className="bg-slate-950 border border-slate-700 text-slate-200 text-xs rounded-lg px-2.5 py-1.5 focus:outline-none font-mono"
              >
                <option value="DSA">Data Structures & Algorithms</option>
                <option value="DBMS">DBMS</option>
                <option value="OOP">OOP & Design Patterns</option>
                <option value="OS">Operating Systems</option>
                <option value="NETWORKS">Computer Networks</option>
              </select>
            </div>

            <input
              type="file"
              accept=".pdf,.txt,.md"
              onChange={(e) => setSelectedFile(e.target.files?.[0] || null)}
              className="text-xs text-slate-400 file:mr-3 file:py-1.5 file:px-3 file:rounded-lg file:border-0 file:text-xs file:font-semibold file:bg-emerald-600 file:text-white hover:file:bg-emerald-500 cursor-pointer"
            />
          </div>

          {selectedFile && (
            <div className="flex items-center justify-between pt-2 border-t border-slate-800 text-xs">
              <span className="text-slate-300 font-mono truncate max-w-[280px]">
                Selected: {selectedFile.name} ({(selectedFile.size / 1024).toFixed(1)} KB)
              </span>
              <button
                type="submit"
                disabled={isUploading}
                className="px-4 py-1.5 bg-cyan-500 hover:bg-cyan-400 text-slate-950 font-bold rounded-lg text-xs font-mono transition shadow disabled:opacity-50"
              >
                {isUploading ? 'Chunking & Embedding...' : 'Index Document'}
              </button>
            </div>
          )}

          {successMsg && (
            <div className="mt-3 p-2 bg-emerald-950/60 border border-emerald-800 text-emerald-300 rounded-lg flex items-center gap-2 text-xs font-mono">
              <CheckCircle2 className="w-4 h-4 flex-shrink-0" />
              <span>{successMsg}</span>
            </div>
          )}

          {errorMsg && (
            <div className="mt-3 p-2 bg-rose-950/60 border border-rose-800 text-rose-300 rounded-lg flex items-center gap-2 text-xs font-mono">
              <AlertCircle className="w-4 h-4 flex-shrink-0" />
              <span>{errorMsg}</span>
            </div>
          )}
        </form>

        {/* Document Library */}
        <h3 className="text-xs font-bold text-slate-300 mb-2 uppercase font-mono flex items-center gap-1.5">
          <Sparkles className="w-3.5 h-3.5 text-cyan-400" />
          <span>Indexed Document Library ({documents.length})</span>
        </h3>

        <div className="flex-1 overflow-y-auto space-y-2 pr-1">
          {documents.length === 0 ? (
            <div className="text-center py-8 text-slate-400 text-xs font-mono">
              No custom documents uploaded yet. The core CS seed knowledge base is actively serving all topics.
            </div>
          ) : (
            documents.map((doc) => (
              <div
                key={doc.id}
                className="bg-slate-900 border border-slate-800 rounded-xl p-3 flex items-center justify-between gap-3 text-xs"
              >
                <div className="flex items-center gap-3">
                  <FileText className="w-4 h-4 text-cyan-400 flex-shrink-0" />
                  <div>
                    <div className="font-semibold text-slate-200">{doc.filename}</div>
                    <div className="text-[10px] text-slate-400 font-mono">
                      {doc.topic} • {doc.chunk_count} vector chunks • {(doc.file_size / 1024).toFixed(1)} KB
                    </div>
                  </div>
                </div>

                <button
                  onClick={() => handleDelete(doc.id)}
                  className="p-1.5 text-slate-400 hover:text-rose-400 rounded-lg hover:bg-slate-800 transition"
                  title="Delete metadata"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
};
