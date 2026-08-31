# 🤖 AI Interview Assistant

The AI Interview Assistant is an AI-powered technical interview preparation platform leveraging LLMs and Retrieval-Augmented Generation (RAG). It provides mock coding and system interviews specialized in **DSA, DBMS, OOP, Operating Systems, and Computer Networks**, delivering context-aware evaluation, coding feedback, and progress tracking.

![AI Interview Assistant Demo](./demo-screenshot.jpg)

## 🏗️ Architecture & Tech Stack

- **Core AI & RAG Engine:** Orchestrated with **LangChain**, utilizing local **FAISS** vector stores for embedding retrieval and context injection.
- **Backend (FastAPI):** Robust REST API handling JWT authentication, session management, and dynamic PDF/Text document ingestion for the knowledge base. Database powered by PostgreSQL.
- **Frontend (React + Tailwind CSS):** A dark-mode, split-screen interview terminal featuring a real-time chat interface and an integrated code/SQL scratchpad.
- **Infrastructure:** Fully containerized using **Docker** for seamless 1-click deployment.

## 🚀 How to Run (Local Deployment)

Run the entire microservices architecture with a single command:

`docker-compose up --build`

- **Web Interface:** http://localhost:3000
- **Backend API (Swagger):** http://localhost:8000/docs
