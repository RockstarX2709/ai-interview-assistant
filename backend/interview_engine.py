import os
import json
import requests
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
import models
from rag_engine import SimpleTFIDFRetriever

# Standard Questions Repository for simulation and live prompt injection
TOPIC_QUESTIONS = {
    "DSA": {
        "Easy": [
            "Explain the difference between an Array and a Linked List. When would you prefer one over the other?",
            "What is a stack and queue? Explain their primary operations (Push/Pop vs Enqueue/Dequeue) and time complexities.",
            "Can you explain the difference between Breadth-First Search (BFS) and Depth-First Search (DFS) on trees or graphs?"
        ],
        "Medium": [
            "Explain how a Hash Map works under the hood. How are collisions handled?",
            "What is a Binary Search Tree (BST)? What is the time complexity of searching, insertion, and deletion, and how does it become O(N) in the worst case?",
            "Can you explain the merge sort algorithm? What is its time and space complexity?"
        ],
        "Hard": [
            "Explain the concept of Dynamic Programming. Can you walk through how you would solve the 'Longest Common Subsequence' (LCS) problem?",
            "What is a Trie data structure? Explain its advantages in autocomplete search terms and compare its space complexity with hash maps.",
            "Explain Dijkstra's shortest path algorithm. How does using a Min-Priority Queue optimize its run time?"
        ]
    },
    "DBMS": {
        "Easy": [
            "What is the difference between Primary Key, Foreign Key, and Unique Key in SQL?",
            "What is the difference between INNER JOIN, LEFT JOIN, and RIGHT JOIN in SQL?",
            "What are DDL and DML in database management? Give examples of commands for each."
        ],
        "Medium": [
            "Explain the ACID properties of a database. Why are they critical for transaction management?",
            "What are database indexes? How do they speed up select queries, and what are the trade-offs regarding insert/update performance?",
            "Explain transaction isolation levels. What are dirty reads, non-repeatable reads, and phantom reads?"
        ],
        "Hard": [
            "What is Database Normalization? Compare BCNF with 3NF, and explain the trade-offs of denormalization in high-traffic applications.",
            "Explain the difference between SQL (Relational) and NoSQL (Document/Key-Value) databases. Under what architectural scenarios would you choose NoSQL over SQL?",
            "What is Sharding and Replication in databases? How do they help scale writes versus reads, and what consistency challenges arise?"
        ]
    },
    "OOP": {
        "Easy": [
            "What are the four pillars of Object-Oriented Programming (OOP)? Briefly describe each.",
            "Explain the difference between Method Overloading and Method Overriding. Provide a quick example.",
            "What is the difference between abstract class and concrete class?"
        ],
        "Medium": [
            "Explain the difference between an Interface and an Abstract Class. When should you use which?",
            "What is composition over inheritance? Why is it generally favored in modern software design?",
            "What is the difference between access modifiers (public, private, protected, default/package) in object oriented languages?"
        ],
        "Hard": [
            "What is the Liskov Substitution Principle (LSP) in SOLID design? Can you give an example of a violation and how to fix it?",
            "Explain the Dependency Inversion Principle. How does Dependency Injection (DI) resolve this principle, and why is it useful for testing?",
            "Explain the Singleton design pattern. What are the threading concerns when initializing a singleton, and how do we solve them (e.g. double-checked locking)?"
        ]
    },
    "OS": {
        "Easy": [
            "What is the difference between a Process and a Thread?",
            "What is a kernel? Explain the difference between user mode and kernel mode.",
            "What is CPU scheduling? Briefly explain FCFS and Round Robin scheduling algorithms."
        ],
        "Medium": [
            "Explain the concept of Virtual Memory and Paging. What is a page fault and how does the OS handle it?",
            "What is a Semaphore and a Mutex? What is the difference, and how do they help with concurrency sync?",
            "Explain the process lifecycle states (New, Ready, Running, Waiting, Terminated) and context switching."
        ],
        "Hard": [
            "What is a Deadlock? Explain the four necessary conditions for a deadlock to occur (Mutual Exclusion, Hold & Wait, No Preemption, Circular Wait).",
            "Explain the difference between paging and segmentation. How does a Translation Lookaside Buffer (TLB) accelerate virtual address translation?",
            "What is thrashing in OS? What causes it, and how does the working set model prevent it?"
        ]
    },
    "CN": {
        "Easy": [
            "What happens when you type 'google.com' in your browser and press Enter? Walk through the main protocol stages.",
            "What is the difference between an IP address and a MAC address? At which OSI layers do they operate?",
            "What is the HTTP protocol? Explain the difference between HTTP and HTTPS (SSL/TLS)."
        ],
        "Medium": [
            "Compare TCP and UDP protocols. When would you choose UDP over TCP for an application?",
            "What is DNS (Domain Name System)? How does recursive querying and caching work when resolving a domain?",
            "Explain the difference between IPv4 and IPv6. Why was IPv6 introduced, and what are its key enhancements?"
        ],
        "Hard": [
            "Explain the concept of Three-Way Handshake in TCP connection establishment. Why is a Two-Way handshake insufficient?",
            "What is TCP congestion control? Explain Slow Start, Congestion Avoidance, and Fast Recovery mechanisms.",
            "Explain the routing protocols: Link State (OSPF) versus Distance Vector (RIP). What are the primary differences in how they construct routing tables?"
        ]
    }
}

KEYWORD_FEEDBACKS = {
    "array": "You mentioned arrays. Remember that arrays have contiguous memory location which yields O(1) random access, but inserting in the middle is O(N). How does this compare to linked list pointers?",
    "linked list": "linked list traversal requires sequential scanning, making search O(N), but insertion/deletion at a known node is O(1). How does memory overhead compare due to pointer storage?",
    "hash": "Collision resolution via separate chaining versus open addressing (like linear probing) has different performance profiles. What happens to hash map performance when load factor is high?",
    "acid": "Consistency ensures the database transitions from one valid state to another. How does consistency tie back to isolation levels?",
    "index": "Indexes are stored in B-Tree/B+ Tree structures. Why is a B+ Tree preferred over a standard binary tree for disk-based database indexes?",
    "interface": "Interfaces define a contract. How do interfaces support multiple inheritance scenarios in languages like Java or C#?",
    "liskov": "The Liskov Substitution Principle says subclasses must be substitutable for their base class without altering program correctness. Can you describe how a Square extending a Rectangle violates this?",
    "process": "A process has its own address space, whereas threads share the memory of their parent process. What are the implications of this sharing regarding thread safety?",
    "deadlock": "To break a deadlock, we must eliminate at least one of the four conditions. How can we prevent circular wait?",
    "handshake": "The 3-way handshake prevents old duplicate connection initiations from causing confusion. How does sequence number synchronization (SYN/ACK) establish state for both endpoints?",
    "dns": "DNS queries use UDP by default because it's fast and stateless. When does a DNS server fall back to TCP?",
    "tcp": "TCP handles packet loss via retransmissions and keeps sequence order. How does the receiver let the sender know that a packet was missed (cumulative vs selective ACKs)?"
}

def call_llm_api(system_prompt: str, user_prompt: str) -> Optional[str]:
    """Call Gemini or OpenAI API based on environment keys, returns text or None if failed."""
    gemini_key = os.getenv("GEMINI_API_KEY")
    openai_key = os.getenv("OPENAI_API_KEY")

    # Try Gemini first
    if gemini_key:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={gemini_key}"
        headers = {"Content-Type": "application/json"}
        payload = {
            "contents": [
                {
                    "role": "user",
                    "parts": [{"text": f"{system_prompt}\n\nCandidate Response / Message:\n{user_prompt}"}]
                }
            ],
            "generationConfig": {
                "temperature": 0.7,
                "maxOutputTokens": 800
            }
        }
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=10)
            if response.status_code == 200:
                res_data = response.json()
                text = res_data['candidates'][0]['content']['parts'][0]['text']
                return text
            else:
                print(f"Gemini API returned status code {response.status_code}: {response.text}")
        except Exception as e:
            print(f"Gemini API call failed: {e}")

    # Try OpenAI
    if openai_key:
        url = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {openai_key}"
        }
        payload = {
            "model": "gpt-4o-mini",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": 0.7
        }
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=10)
            if response.status_code == 200:
                res_data = response.json()
                text = res_data['choices'][0]['message']['content']
                return text
            else:
                print(f"OpenAI API returned status code {response.status_code}: {response.text}")
        except Exception as e:
            print(f"OpenAI API call failed: {e}")

    return None

def get_rag_context(session: models.InterviewSession, query: str) -> str:
    """Retrieve top-K matching document chunks if documents exist for user/session."""
    docs = session.documents
    if not docs:
        # Fallback to general documents for this user
        docs = session.user.documents

    if not docs:
        return ""

    # Aggregate document chunks
    all_chunks = []
    for doc in docs:
        # Document contents already chunked or split
        chunks = doc.content_text.split("\n\n")
        all_chunks.extend([c.strip() for c in chunks if c.strip()])

    if not all_chunks:
        return ""

    try:
        retriever = SimpleTFIDFRetriever(all_chunks)
        results = retriever.retrieve(query, top_k=2)
        context_str = "\n\n".join([f"[Source Chunk]: {chunk}" for chunk, score in results if score > 0.05])
        if context_str:
            return f"\n=== RAG CONTEXT (from Candidate's Uploaded Materials) ===\n{context_str}\n======================================================\n"
    except Exception as e:
        print(f"Error in RAG retrieval: {e}")
    
    return ""

def generate_next_message(session_id: int, db: Session, user_message: Optional[str] = None) -> str:
    """Core logic to conduct the mock interview. Progresses state, appends conversation, returns next message."""
    session = db.query(models.InterviewSession).filter(models.InterviewSession.id == session_id).first()
    if not session:
        return "Session not found."

    # Fetch existing conversation history
    history_list = (
    db.query(models.Message)
    .filter(models.Message.session_id == session_id)
    .order_by(models.Message.id)
    .all()
)
    message_count = len(history_list)

    # Maximum turns per interview (e.g. 6 messages total: 3 interviewer questions, 3 user answers)
    max_turns = 6

    # 1. INITIAL QUESTION GENERATION
    if message_count == 0 or not user_message:
        # Select first question based on topic & difficulty
        questions = TOPIC_QUESTIONS.get(session.topic, {}).get(session.difficulty, ["Explain key concepts in this topic."])
        initial_q = questions[0]
        
        # Save interviewer question to DB
        msg = models.Message(session_id=session_id, sender="ai", content=initial_q)
        db.add(msg)
        db.commit()
        return initial_q

    # Save candidate response
    user_msg_db = models.Message(session_id=session_id, sender="user", content=user_message)
    db.add(user_msg_db)
    db.commit()

    # Refresh history after saving
    history_list = db.query(models.Message).filter(models.Message.session_id == session_id).all()
    
    # 2. CHECK IF INTERVIEW ENDED
    # AI questions = 0, 2, 4, etc. User responses = 1, 3, 5, etc.
    # Total messages in standard interview: 6 messages (3 turns)
    if len(history_list) >= max_turns:
        completion_msg = "The interview is now complete! Thank you for participating. Please click the 'Submit & Grade' button below to compile and view your comprehensive analytical scorecard."
        ai_msg_db = models.Message(session_id=session_id, sender="ai", content=completion_msg)
        db.add(ai_msg_db)
        db.commit()
        return completion_msg

    # 3. RETRIEVE DOCUMENT CONTEXT (RAG)
    rag_context = get_rag_context(session, user_message)

    # 4. GENERATE RESPONSE (Live API or High-Fidelity Simulation)
    api_response = None
    system_prompt = (
        f"You are a professional technical interviewer conducting a mock interview on the topic '{session.topic}' at a '{session.difficulty}' level.\n"
        f"Interact with the candidate. Provide brief, constructive follow-up comments on their previous response, "
        f"and then ask the next technical question from the domain.\n"
        f"Keep your responses professional, realistic, and focused. Do not give away the score or full answers yet.\n"
        f"Context materials: {rag_context if rag_context else 'None provided.'}"
    )

    api_response = call_llm_api(system_prompt, user_message)

    if api_response:
        ai_response = api_response
    else:
        # Fallback to high-fidelity Simulation Mode
        # Determine current question index
        current_question_idx = len(history_list) // 2
        questions = TOPIC_QUESTIONS.get(session.topic, {}).get(session.difficulty, ["Explain key concepts in this topic."])
        
        # Get next question, or loop back
        next_q = questions[min(current_question_idx, len(questions) - 1)]

        # Keyword mapping for realistic follow-up comments
        feedback_prefix = "Interesting response. "
        user_message_lower = user_message.lower()
        matched_feedbacks = []
        for kw, fb in KEYWORD_FEEDBACKS.items():
            if kw in user_message_lower:
                matched_feedbacks.append(fb)

        if matched_feedbacks:
            feedback_prefix = matched_feedbacks[0] + " "
        else:
            feedback_prefix = f"That is a good explanation of the core aspects of {session.topic}. Let's build on that. "

        ai_response = f"{feedback_prefix}For our next question: {next_q}"

    # Save AI message to DB
    ai_msg_db = models.Message(session_id=session_id, sender="ai", content=ai_response)
    db.add(ai_msg_db)
    db.commit()

    return ai_response

def generate_final_report(session_id: int, db: Session) -> Dict[str, Any]:
    """Compiles the interview history, runs grading checks, and updates session with score and feedback report."""
    session = db.query(models.InterviewSession).filter(models.InterviewSession.id == session_id).first()
    if not session:
        return {"error": "Session not found"}

    history = db.query(models.Message).filter(models.Message.session_id == session_id).all()
    if not history:
        return {"error": "No interview history found"}

    # Format transcript for evaluator
    transcript = []
    for msg in history:
        transcript.append(f"{msg.sender.upper()}: {msg.content}")
    transcript_str = "\n".join(transcript)

    rag_context = get_rag_context(session, "interview summary")

    system_prompt = (
        f"You are a Senior Technical Recruiter grading a mock technical interview.\n"
        f"Evaluate the transcript of the candidate's responses on the topic '{session.topic}' with difficulty '{session.difficulty}'.\n"
        f"RAG Document context available: {bool(rag_context)}.\n"
        f"Analyze the transcript and provide a response in STRICT JSON format with the following keys:\n"
        f"1. 'score': A float between 0 and 100 representing their overall performance.\n"
        f"2. 'correctness': A float between 0 and 100 for technical correctness of their answers.\n"
        f"3. 'communication': A float between 0 and 100 for explanation clarity.\n"
        f"4. 'concepts': A float between 0 and 100 for depth of computer science concepts.\n"
        f"5. 'breakdown': A markdown string summarizing strengths, weaknesses, and direct feedback on how they can improve.\n"
        f"6. 'suggested_study': A markdown string with specific references, study links, or concepts they should read next (leverage the RAG document content if relevant).\n\n"
        f"Output ONLY the JSON object. Do not include markdown code block syntax (like ```json) in your raw response."
    )

    api_response = call_llm_api(system_prompt, transcript_str)

    report_data = None
    if api_response:
        # Attempt to parse json
        try:
            # Clean possible markdown formatting
            cleaned_res = api_response.strip()
            if cleaned_res.startswith("```json"):
                cleaned_res = cleaned_res[7:]
            if cleaned_res.endswith("```"):
                cleaned_res = cleaned_res[:-3]
            cleaned_res = cleaned_res.strip()
            report_data = json.loads(cleaned_res)
        except Exception as e:
            print(f"Failed to parse LLM grading JSON: {e}. Raw response: {api_response}")

    # Simulation Fallback Report
    if not report_data:
        # Calculate simulated score based on responses length and simple keyword matching
        words_count = 0
        keywords_matched = 0
        for msg in history:
            if msg.sender == "user":
                words_count += len(msg.content.split())
                for kw in KEYWORD_FEEDBACKS.keys():
                    if kw in msg.content.lower():
                        keywords_matched += 1

        # Base calculations
        correctness = min(60.0 + (keywords_matched * 8.0), 96.0)
        communication = min(55.0 + (words_count / 10.0), 95.0)
        concepts = min(50.0 + (keywords_matched * 10.0), 94.0)
        
        # Adjust based on difficulty
        if session.difficulty == "Medium":
            correctness -= 5
            concepts -= 5
        elif session.difficulty == "Hard":
            correctness -= 10
            concepts -= 10
            
        overall_score = round((correctness + communication + concepts) / 3, 1)

        breakdown = (
            f"### Interview Evaluation Summary\n\n"
            f"You completed the **{session.topic}** ({session.difficulty}) technical mock interview. "
            f"Your performance has been evaluated across three core competencies:\n\n"
            f"- **Technical Correctness**: {correctness}%\n"
            f"- **Communication & Articulation**: {communication}%\n"
            f"- **Core CS Concept Depth**: {concepts}%\n\n"
            f"#### Key Strengths\n"
            f"- Demonstrated active engagement and provided descriptive answers (average response length: {round(words_count/max(1, len(history)//2))} words).\n"
            f"- Correctly identified and explained key domain concepts during the dialog.\n\n"
            f"#### Areas for Improvement\n"
            f"- Make sure to write structured step-by-step logic when solving design and algorithmic questions.\n"
            f"- Try to use formal terminology (such as Big-O notation, memory addresses, standard OSI layers) to make explanations sound more professional."
        )

        suggested_study = (
            f"#### Recommended Study Resources\n"
            f"1. **Core Review**: Brush up on standard reference materials for `{session.topic}`.\n"
            f"2. **Mock Practice**: Retake this mock interview on `Medium` or `Hard` to test depth of knowledge.\n"
            f"3. **RAG Reference**: Upload custom notes or reference papers to receive specific questions based directly on your documents."
        )

        report_data = {
            "score": overall_score,
            "correctness": correctness,
            "communication": communication,
            "concepts": concepts,
            "breakdown": breakdown,
            "suggested_study": suggested_study
        }

    # Save to session
    session.score = report_data.get("score")
    session.feedback_report = json.dumps(report_data)
    session.status = "completed"
    
    # Calculate duration
    if history:
        time_diff = history[-1].timestamp - history[0].timestamp
        session.duration_seconds = max(int(time_diff.total_seconds()), 10) # minimum 10 seconds

    db.commit()

    return report_data
