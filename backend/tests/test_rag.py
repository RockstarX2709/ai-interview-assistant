import pytest
from app.rag.vector_store import VectorStore
from app.rag.document_processor import DocumentProcessor
from app.rag.interview_chains import InterviewChain

def test_vector_store_seed_and_search(tmp_path):
    vs = VectorStore(index_dir=str(tmp_path))
    vs.seed_initial_knowledge()

    assert vs.index.ntotal > 0
    assert len(vs.metadata) > 0

    # Test DSA similarity search
    results_dsa = vs.similarity_search("Tell me about Dynamic Programming knapsack", topic="DSA", k=2)
    assert len(results_dsa) > 0
    assert results_dsa[0]["topic"] == "DSA"
    assert "Dynamic Programming" in results_dsa[0]["content"]

    # Test DBMS search
    results_db = vs.similarity_search("How do B+ Trees and ACID work?", topic="DBMS", k=2)
    assert len(results_db) > 0
    assert results_db[0]["topic"] == "DBMS"

def test_document_processor_chunking(tmp_path):
    vs = VectorStore(index_dir=str(tmp_path))
    dp = DocumentProcessor(chunk_size=100, chunk_overlap=20)
    
    sample_text = (
        "Operating systems manage hardware resources. Virtual memory creates an abstraction of physical RAM. "
        "Page tables map virtual addresses to physical frames. When a page is missing, a Page Fault occurs. "
        "Thrashing happens when the OS spends more time swapping pages than executing user code."
    ).encode("utf-8")

    # Override vector store in dp for testing
    import app.rag.document_processor as dp_mod
    dp_mod.vector_store = vs

    chunks = dp.process_and_index(sample_text, "os_notes.txt", "OS")
    assert chunks >= 2
    assert vs.index.ntotal >= chunks

@pytest.mark.asyncio
async def test_interview_chain_opening_and_evaluation():
    chain = InterviewChain()
    
    # Opening question
    q, sources = await chain.generate_opening("DSA", "MID", "MOCK_INTERVIEW")
    assert len(q) > 20
    assert "LRU" in q or "DSA" in q

    # Candidate turn evaluation
    ai_resp, rag_sources, eval_data = await chain.evaluate_and_respond(
        session_topic="DSA",
        difficulty="MID",
        history=[{"role": "ai", "content": q}],
        user_message="I would implement an LRU cache using a HashMap and a Doubly Linked List for O(1) operations.",
        code_snippet="class LRUCache:\n    def __init__(self, capacity):\n        self.cap = capacity"
    )

    assert len(ai_resp) > 0
    assert eval_data["evaluated"] is True
    assert eval_data["topic"] == "DSA"

    # Scorecard generation
    scorecard = await chain.generate_scorecard(
        session_topic="DSA",
        difficulty="MID",
        history=[
            {"role": "ai", "content": q},
            {"role": "user", "content": "I would use a HashMap and Doubly Linked list."}
        ]
    )
    assert "overall_score" in scorecard
    assert "grade" in scorecard
    assert len(scorecard["strengths"]) > 0
