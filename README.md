# AI Interview Assistant 🤖🎓

An AI-powered technical interview preparation platform specialized in **Data Structures & Algorithms (DSA), Database Management Systems (DBMS), Object-Oriented Programming (OOP), Operating Systems (OS), and Computer Networks (CN)**, built with **LangChain, FAISS Vector Database, FastAPI, PostgreSQL, and React**.

---

## 🏛️ System Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           REACT INTERVIEW WORKSPACE                         │
│  • AI Interviewer Chat Stream (Markdown, TTS Audio, Syntax Highlighting)    │
│  • Multi-Language Code & SQL Scratchpad (Python, JS, C++, Java, SQL)        │
│  • Live RAG Context Inspector & Ground-Truth Knowledge Cards                │
│  • Comprehensive Bar Raiser Scorecards & Session History Browser            │
│  • PDF / Study Notes Ingestion UI                                           │
└──────────────────────────────────────▲──────────────────────────────────────┘
                                       │ REST API + JWT Authentication
┌──────────────────────────────────────▼──────────────────────────────────────┐
│                            FASTAPI BACKEND CORE                             │
│  • JWT Auth & User Profile Management (Bcrypt + OAuth2 Bearer)              │
│  • Session & Conversation History Ledger (PostgreSQL / SQLite via SQLAlchemy)│
│  • Document Ingestion (pypdf + RecursiveCharacterTextSplitter)              │
└──────────────────┬──────────────────────────────────────┬───────────────────┘
                   │                                      │
                   ▼                                      ▼
┌──────────────────────────────────────┐┌─────────────────────────────────────┐
│       LANGCHAIN RAG ORCHESTRATOR     ││          LOCAL FAISS VECTOR DB      │
│ • Candidate Evaluation Chains        ││ • 384-dimensional Semantic Index    │
│ • Progressive Follow-up Generator    ││ • Pre-seeded CS Knowledge Base      │
│ • Multi-Metric Scorecard Generator   ││ • Dynamic PDF/Notes Vector Indexing │
│ • Multi-LLM Provider (OpenAI/Claude) ││ • Cosine / Inner Product Search     │
└──────────────────────────────────────┘└─────────────────────────────────────┘
```

---

## 🚀 Quick Start (Single-Command Docker Compose)

```bash
# 1. (Optional) Set your OpenAI or Anthropic API key in .env
cp .env.example .env

# 2. Spin up Backend, Frontend, and PostgreSQL database
docker-compose up --build
```

- **React Interview Terminal**: [http://localhost:3000](http://localhost:3000)
- **FastAPI OpenAPI Swagger Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **Backend Health Check**: [http://localhost:8000/health](http://localhost:8000/health)

---

## 💻 Local Development Setup (Without Docker)

### 1. Run FastAPI Backend
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Run automated test suite
pytest -v

# Start backend server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 2. Run React Frontend
```bash
cd frontend
npm install
npm run dev
```
Open [http://localhost:3000](http://localhost:3000).

---

## 🧪 Automated Testing

Automated test suites cover:
- **Vector Store**: FAISS initialization, vector search, and topic filtering.
- **Document Ingestion**: PDF & text parsing, text chunking, and embedding.
- **Interview Chains**: Opening questions, answer evaluation, and scorecards.
- **API & Auth**: User registration, demo login, session creation, chat messaging, and evaluation.

```bash
cd backend
pytest -v
```
