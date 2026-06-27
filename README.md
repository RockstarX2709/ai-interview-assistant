# AI-Powered Interview Preparation Assistant

A full-stack, responsive technical mock interview simulator. Practice core Computer Science engineering interviews across Data Structures & Algorithms (DSA), Database Management Systems (DBMS), Object-Oriented Programming (OOP), Operating Systems (OS), and Computer Networks (CN). The platform uses Retrieval-Augmented Generation (RAG) to query uploaded document context and customize interview questions, generating a detailed analytics scorecard and a post-interview feedback report.

## Tech Stack
- **Frontend**: React (Vite) styled with premium Vanilla CSS
- **Backend**: FastAPI (Python 3.10)
- **Database**: SQLite (via SQLAlchemy)
- **RAG Engine**: Pure Python TF-IDF Vector Cosine-Similarity (zero compilation issues, offline ready)
- **Containerization**: Docker & Docker Compose

---

## Getting Started

### Option 1: Run with Docker Compose (Recommended)
You can run the entire multi-container service stack instantly. In the project root, run:
```bash
docker-compose up --build
```
This builds and serves:
* **React Frontend**: [http://localhost:3000](http://localhost:3000)
* **FastAPI Backend**: [http://localhost:8000](http://localhost:8000)

To pass live API keys to the containers, edit the `.env` file first or run:
```bash
GEMINI_API_KEY="your_key" docker-compose up --build
```

---

### Option 2: Run Locally (Development)

#### 1. Start the Backend
1. Navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Start the FastAPI development server:
   ```bash
   uvicorn main:app --reload --port 8000
   ```

#### 2. Start the Frontend
1. Navigate to the frontend directory:
   ```bash
   cd ../frontend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Run the Vite development server:
   ```bash
   npm run dev
   ```
4. Access the application in your browser at `http://localhost:3000`.

---

## Features Walkthrough

1. **Authentication**: Register a new user and log in to start tracking your interview records.
2. **Dashboard**: Setup a new mock interview session by selecting a Topic and Difficulty. Upload context PDFs/txt materials to trigger RAG context parsing.
3. **API Keys**: Configure custom Gemini or OpenAI API keys inside the navbar settings popup. If left blank, the platform executes in **Simulated Offline Mode** with standard pre-configured questions and keyword-based evaluations.
4. **Interview Room**: Answer AI interviewer prompts. You can draft schemas or code logic in the split-view **Technical Sandbox** before inserting them into your response.
5. **Scorecard**: Review comprehensive scores (Technical Correctness, Communication, Concept Mastery) and suggested study materials customized via document reference searches.
