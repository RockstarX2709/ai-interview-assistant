from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.database import init_db
from app.rag.vector_store import vector_store
from app.api import auth, sessions, documents, topics

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize DB schema & seed FAISS vector store
    print("[Startup] Initializing database schema...")
    await init_db()
    print("[Startup] Seeding initial CS core knowledge base in FAISS...")
    vector_store.seed_initial_knowledge()
    print("[Startup] AI Interview Assistant Engine ready.")
    yield
    # Shutdown
    print("[Shutdown] Cleaning up resources...")

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API Routers
app.include_router(auth.router, prefix=settings.API_V1_STR)
app.include_router(sessions.router, prefix=settings.API_V1_STR)
app.include_router(documents.router, prefix=settings.API_V1_STR)
app.include_router(topics.router, prefix=settings.API_V1_STR)

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "AI Interview Assistant API",
        "faiss_total_vectors": vector_store.index.ntotal if vector_store.index else 0
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
