export type Topic = 'DSA' | 'DBMS' | 'OOP' | 'OS' | 'NETWORKS';
export type Difficulty = 'JUNIOR' | 'MID' | 'SENIOR';
export type Mode = 'MOCK_INTERVIEW' | 'STUDY_PRACTICE';

export interface User {
  id: string;
  email: string;
  full_name: string;
  created_at?: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user_id: string;
  email: string;
  full_name: string;
}

export interface RAGSource {
  content: string;
  topic: string;
  source: string;
  score?: number;
}

export interface ChatMessage {
  id: string;
  session_id: string;
  role: 'ai' | 'user' | 'system';
  content: string;
  code_snippet?: string;
  language?: string;
  rag_sources?: RAGSource[];
  evaluation?: Record<string, any>;
  created_at: string;
}

export interface SessionEvaluation {
  id: string;
  session_id: string;
  overall_score: number;
  technical_score: number;
  communication_score: number;
  problem_solving_score: number;
  grade: string;
  strengths: string[];
  improvements: string[];
  summary: string;
  created_at: string;
}

export interface InterviewSession {
  id: string;
  user_id: string;
  topic: Topic;
  difficulty: Difficulty;
  mode: Mode;
  title: string;
  status: 'IN_PROGRESS' | 'COMPLETED';
  created_at: string;
  updated_at: string;
  messages?: ChatMessage[];
  message_count?: number;
  evaluation?: SessionEvaluation;
}

export interface TopicInfo {
  id: Topic;
  name: string;
  description: string;
  icon: string;
  color: string;
  questionCount: number;
  keySkills: string[];
}

export interface DocumentItem {
  id: string;
  filename: string;
  file_type: string;
  topic: string;
  chunk_count: number;
  file_size: number;
  uploaded_at: string;
}
