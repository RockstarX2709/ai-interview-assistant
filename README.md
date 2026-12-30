# 🤖 AI Interview Assistant

The AI Interview Assistant is an AI-powered technical interview preparation platform leveraging LLMs and Retrieval-Augmented Generation (RAG). It provides mock coding and system interviews specialized in **DSA, DBMS, OOP, Operating Systems, and Computer Networks**, delivering context-aware evaluation, coding feedback, and progress tracking.

![AI Interview Assistant Demo](./demo-screenshot.jpg)

## 🏗️ Architecture & Tech Stack

- **Core AI & RAG Engine:** Orchestrated with **LangChain**, utilizing local **FAISS** vector stores for embedding retrieval and context injection.
- **Backend (FastAPI):** Robust REST API handling JWT authentication, session management, and dynamic PDF/Text document ingestion for the knowledge base. Database powered by PostgreSQL.
- **Frontend (React + Tailwind CSS):** A dark-mode, split-screen interview terminal featuring a real-time chat interface and an integrated code/SQL scratchpad.
- **Infrastructure:** Fully containerized using **Docker** for seamless 1-click deployment.

## 🚀 How to Run & Open

### Option 1: Docker (Recommended)

Run the entire microservices architecture with a single command:

```bash
docker-compose up --build
```

Then open in your browser:
- **Web Interface:** http://localhost:3000
- **Backend API (Swagger):** http://localhost:8000/docs

### Option 2: Local Development (Without Docker)

Works out of the box with SQLite and built-in local evaluation fallback (no Postgres or LLM API keys required).

1. **Start the Backend (FastAPI):**
   ```bash
   cd backend
   python3 -m venv .venv
   .venv/bin/pip install -r requirements.txt
   .venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
   ```

2. **Start the Frontend (React + Vite):**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
   *(If port `8000` is already in use, run uvicorn on `--port 8001` and start Vite with `BACKEND_URL=http://127.0.0.1:8001 npm run dev`.)*

3. **Open the App:**
   - Visit **http://localhost:3000** (or **http://127.0.0.1:3000**) in your browser.
   - Click **Sign In / Demo** → **Instant 1-Click Demo Candidate Mode** to launch a mock interview right away.
   - Backend API docs are available at **http://localhost:8000/docs**.
