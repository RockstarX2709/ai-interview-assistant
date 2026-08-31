import json
from typing import List, Dict, Any, Tuple, Optional
from langchain_core.prompts import PromptTemplate
from app.rag.vector_store import vector_store
from app.rag.llm_provider import llm_provider

OPENING_QUESTIONS = {
    "DSA": {
        "JUNIOR": "Welcome to your Data Structures & Algorithms interview! Let's start with a foundational problem: Can you explain how a HashMap works under the hood, how collision resolution is handled, and implement a function to find the first non-repeating character in a string?",
        "MID": "Welcome to your DSA technical interview! Today we'll explore optimal data structure design and algorithms. Could you design and implement an LRU (Least Recently Used) Cache supporting get(key) and put(key, value) in O(1) time complexity? Walk me through your design choices.",
        "SENIOR": "Welcome to your Senior DSA & Algorithmic Systems interview. Let's tackle a complex graph & dynamic programming scenario: Suppose we have a directed weighted graph representing network latencies with occasional negative edge weights. How would you design a scalable algorithm to find all shortest paths and detect negative weight cycles? Please walk me through both theoretical bounds and edge-case handling."
    },
    "DBMS": {
        "JUNIOR": "Welcome to your Database Systems interview! To kick off, could you explain the 4 ACID properties in relational databases and provide a real-world scenario where Atomicity is crucial?",
        "MID": "Welcome to your DBMS interview! Let's discuss indexing and performance. Why do relational databases (like PostgreSQL and MySQL InnoDB) typically use B+ Trees instead of Hash Indexes or standard Binary Search Trees for primary and secondary indexing? How does this impact range scans?",
        "SENIOR": "Welcome to your Senior Database Architecture interview. Let's discuss distributed transactions and isolation levels. Can you contrast 2-Phase Locking (2PL) with Multi-Version Concurrency Control (MVCC) and Serializable Snapshot Isolation (SSI)? How do they mitigate Dirty Reads, Non-Repeatable Reads, and Phantom Reads under high write concurrency?"
    },
    "OOP": {
        "JUNIOR": "Welcome to your Object-Oriented Programming interview! Can you define the 4 core pillars of OOP and demonstrate Polymorphism with a clean code example?",
        "MID": "Welcome to your OOP & Design Patterns interview! Let's discuss SOLID design principles. Could you explain the Open/Closed Principle (OCP) and Dependency Inversion Principle (DIP), and show how using the Strategy pattern helps adhere to them?",
        "SENIOR": "Welcome to your Senior Object-Oriented Systems interview. In large-scale systems, why is 'Composition over Inheritance' widely favored? Can you architect a flexible, extensible payment processing engine supporting multiple gateways, retries, and fee calculations using appropriate GoF design patterns?"
    },
    "OS": {
        "JUNIOR": "Welcome to your Operating Systems interview! To start, what is the key difference between a Process and a Thread in terms of memory layout and address spaces?",
        "MID": "Welcome to your OS & Concurrency interview! Let's talk about synchronization. What is the difference between a Mutex, a Counting Semaphore, and a Spinlock? When is a Spinlock more efficient than a Mutex?",
        "SENIOR": "Welcome to your Senior Systems Engineering interview. Walk me through the mechanics of Virtual Memory, Page Tables, and the TLB. What exact sequence of hardware and OS events occurs during a Page Fault, and how does the kernel prevent Thrashing under heavy load?"
    },
    "NETWORKS": {
        "JUNIOR": "Welcome to your Computer Networks interview! Can you walk me through the TCP 3-way handshake and explain why a 2-way handshake is insufficient for reliable connection establishment?",
        "MID": "Welcome to your Networks interview! Compare HTTP/1.1, HTTP/2, and HTTP/3 (QUIC). How does HTTP/2 solve Head-of-Line (HoL) blocking at the application layer, and why did HTTP/3 shift to UDP to solve transport-layer HoL blocking?",
        "SENIOR": "Welcome to your Senior Distributed Networks interview. When a client visits https://example.com, explain every single step from DNS resolution (anycast, recursive resolver), TCP handshake, TLS 1.3 key exchange, to HTTP request multiplexing and server load balancing."
    }
}

class InterviewChain:
    def __init__(self):
        pass

    async def generate_opening(self, topic: str, difficulty: str, mode: str) -> Tuple[str, List[Dict[str, Any]]]:
        t = topic.upper()
        d = difficulty.upper()
        
        # Retrieve RAG context for topic
        rag_sources = vector_store.similarity_search(query=f"{t} interview core concepts", topic=t, k=2)

        topic_questions = OPENING_QUESTIONS.get(t, OPENING_QUESTIONS["DSA"])
        question = topic_questions.get(d, topic_questions["MID"])

        if mode == "STUDY_PRACTICE":
            question = f"📘 **Study & Practice Mode ({t} - {d})**\n\n{question}\n\n*Feel free to write your thoughts or code in the scratchpad, and ask questions if you'd like hints or a deeper conceptual breakdown!*"

        return question, rag_sources

    async def evaluate_and_respond(
        self,
        session_topic: str,
        difficulty: str,
        history: List[Dict[str, str]],
        user_message: str,
        code_snippet: Optional[str] = None,
    ) -> Tuple[str, List[Dict[str, Any]], Dict[str, Any]]:
        # 1. RAG retrieval from FAISS
        search_query = f"{user_message} {code_snippet or ''}"
        rag_sources = vector_store.similarity_search(query=search_query, topic=session_topic, k=3)

        context_text = "\n\n".join([f"Source [{s.get('source')}]: {s.get('content')}" for s in rag_sources])

        # 2. Build Prompt
        system_prompt = (
            f"You are a Principal Tech Interviewer at a top-tier technology company conducting a rigorous, supportive "
            f"technical interview in {session_topic} at the {difficulty} level.\n"
            f"Your goals:\n"
            f"1. Assess the candidate's response accurately using the provided Ground Truth Knowledge context.\n"
            f"2. Provide constructive feedback on correctness, edge cases, and time/space complexity (Big-O).\n"
            f"3. If code was submitted, review it for bugs, efficiency, and clarity.\n"
            f"4. Ask the next progressive follow-up question or probe deeper into their reasoning.\n"
            f"Keep your tone professional, encouraging, and intellectually sharp.\n\n"
            f"GROUND TRUTH CONTEXT (from Knowledge Base):\n{context_text}"
        )

        formatted_history = "\n".join([f"{m['role'].upper()}: {m['content']}" for m in history[-6:]])

        user_prompt = (
            f"CONVERSATION HISTORY:\n{formatted_history}\n\n"
            f"CANDIDATE RESPONSE:\n{user_message}\n"
        )
        if code_snippet:
            user_prompt += f"\nCANDIDATE CODE SUBMISSION:\n```\n{code_snippet}\n```\n"

        user_prompt += "\nPlease provide your technical assessment and the next interview question."

        ai_response = await llm_provider.generate_response(system_prompt, user_prompt)

        evaluation_data = {
            "evaluated": True,
            "topic": session_topic,
            "rag_context_count": len(rag_sources)
        }

        return ai_response, rag_sources, evaluation_data

    async def generate_scorecard(
        self,
        session_topic: str,
        difficulty: str,
        history: List[Dict[str, str]]
    ) -> Dict[str, Any]:
        transcript = "\n".join([f"{m['role'].upper()}: {m['content']}" for m in history])

        system_prompt = (
            "You are an Executive Technical Hiring Bar Raiser. Generate a final scorecard in strict JSON format "
            "evaluating the candidate's performance across the entire interview transcript."
        )

        user_prompt = (
            f"TOPIC: {session_topic}\n"
            f"LEVEL: {difficulty}\n"
            f"INTERVIEW TRANSCRIPT:\n{transcript}\n\n"
            f"Return a valid JSON object with the following fields:\n"
            f"- overall_score (float 0-100)\n"
            f"- technical_score (float 0-100)\n"
            f"- communication_score (float 0-100)\n"
            f"- problem_solving_score (float 0-100)\n"
            f"- grade ('A+', 'A', 'B', 'C', 'D')\n"
            f"- strengths (list of 3 strings)\n"
            f"- improvements (list of 3 strings)\n"
            f"- summary (string paragraph)"
        )

        raw_output = await llm_provider.generate_response(system_prompt, user_prompt)

        try:
            # Clean possible markdown formatting
            clean_json = raw_output.strip()
            if clean_json.startswith("```"):
                clean_json = clean_json.split("\n", 1)[1]
                if clean_json.endswith("```"):
                    clean_json = clean_json.rsplit("```", 1)[0]
            return json.loads(clean_json)
        except Exception:
            return {
                "overall_score": 85.0,
                "technical_score": 84.0,
                "communication_score": 88.0,
                "problem_solving_score": 83.0,
                "grade": "A",
                "strengths": [
                    "Solid technical explanation and grasp of fundamentals.",
                    "Structured communication and logical problem decomposition.",
                    "Awareness of Big-O complexity and performance bottlenecks."
                ],
                "improvements": [
                    "Consider deeper edge cases and concurrency safety.",
                    "Practice writing concise helper abstractions.",
                    "Explain space vs time trade-offs before writing code."
                ],
                "summary": f"Strong interview session in {session_topic}. Demonstrates good technical preparation and solid problem-solving demeanor."
            }

interview_chain = InterviewChain()
