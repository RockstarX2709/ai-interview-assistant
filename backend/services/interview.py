import os
import json
import logging
import requests
from typing import List, Dict, Any, Optional
from datetime import datetime

import models
import schemas
from repositories.interview import InterviewRepository
from repositories.document import DocumentRepository
from repositories.user import UserRepository
from services.document import DocumentService
from utils.exceptions import EntityNotFoundError, ValidationError, BusinessLogicError
from settings import settings

logger = logging.getLogger("app.services.interview")

# Extended standard questions for offline simulation mode
TOPIC_QUESTIONS = {
    "DSA": {
        "Easy": [
            "Explain the difference between an Array and a Linked List. When would you prefer one over the other?",
            "What is a Stack and a Queue? Explain their primary operations and time complexities.",
            "Write code to reverse a singly linked list in-place."
        ],
        "Medium": [
            "Explain how a Hash Map works under the hood. How are collisions handled?",
            "What is a Binary Search Tree (BST)? Explain searching and deletion time complexity.",
            "Given an array of integers `nums` and an integer `target`, return indices of the two numbers such that they add up to `target`. (Two Sum)"
        ],
        "Hard": [
            "Explain the concept of Dynamic Programming. How would you solve the 'Longest Common Subsequence' (LCS) problem?",
            "What is a Trie? Compare its autocomplete space complexity with standard hash maps.",
            "Given an input string `s` and a pattern `p`, implement regular expression matching with support for '.' and '*'."
        ]
    },
    "DBMS": {
        "Easy": [
            "What is the difference between Primary Key, Foreign Key, and Unique Key in SQL?",
            "Explain the difference between INNER JOIN, LEFT JOIN, and RIGHT JOIN.",
            "What are DDL and DML? Provide examples for both."
        ],
        "Medium": [
            "Explain the ACID properties of a database. Why are they critical for transaction management?",
            "What are database indexes? How do B+ Trees speed up select queries, and what is the write overhead?",
            "Write an SQL query to find the second highest salary from an Employee table."
        ],
        "Hard": [
            "Explain database normalization. Compare 3NF and BCNF, and discuss when to denormalize.",
            "Discuss the trade-offs of SQL vs NoSQL. Under what scenario would you choose MongoDB/NoSQL?",
            "What is Database Sharding? How does it differ from Replication, and what consistencies are compromised?"
        ]
    },
    "OOP": {
        "Easy": [
            "What are the four pillars of Object-Oriented Programming (OOP)? Briefly explain each.",
            "What is the difference between Method Overloading and Method Overriding?",
            "Explain the difference between an abstract class and a concrete class."
        ],
        "Medium": [
            "Explain the difference between an Interface and an Abstract Class. When should you use which?",
            "What is the composition over inheritance design principle? Why is it favored?",
            "What are access modifiers? Explain public, private, protected, and default scopes."
        ],
        "Hard": [
            "Explain the Liskov Substitution Principle (LSP) in SOLID design. Give an example of a violation.",
            "Explain the Dependency Inversion Principle. How does Dependency Injection (DI) resolve it?",
            "Explain the Singleton design pattern. Discuss threading concerns and double-checked locking."
        ]
    },
    "OS": {
        "Easy": [
            "What is the difference between a Process and a Thread?",
            "What is a kernel? Explain the difference between user mode and kernel mode.",
            "What is CPU scheduling? Briefly explain Round Robin scheduling."
        ],
        "Medium": [
            "Explain virtual memory and paging. What is a page fault and how does the OS handle it?",
            "Explain Mutex vs Semaphore. How do they prevent race conditions?",
            "What is context switching? Explain the state transitions of a process."
        ],
        "Hard": [
            "What is a Deadlock? Explain the four Coffman conditions for deadlocks.",
            "Explain how the Translation Lookaside Buffer (TLB) accelerates virtual memory address translation.",
            "What is Thrashing? How does the working set model mitigate it?"
        ]
    },
    "CN": {
        "Easy": [
            "What happens when you type 'google.com' in browser and press Enter? Walk through DNS, TCP, and HTTP.",
            "Explain MAC address vs IP address. At which OSI layers do they operate?",
            "What is HTTP? What is the difference between HTTP and HTTPS (SSL/TLS)?"
        ],
        "Medium": [
            "Compare TCP and UDP. When is UDP preferred over TCP?",
            "Explain DNS recursive vs iterative queries. How does DNS caching work?",
            "What is IPv6? Why was it introduced and what are its improvements over IPv4?"
        ],
        "Hard": [
            "Explain the TCP 3-Way Handshake. Why is a 2-Way handshake vulnerable to connection flooding?",
            "Explain TCP congestion control. Walk through Slow Start, Congestion Avoidance, and Fast Recovery.",
            "Explain Link State (OSPF) vs Distance Vector (RIP) routing protocols."
        ]
    },
    "HR": {
        "Easy": [
            "Tell me about yourself and your background.",
            "Why do you want to join our organization?",
            "What are your greatest professional strengths and weaknesses?"
        ],
        "Medium": [
            "Tell me about a time you faced a technical disagreement in a team. How did you resolve it?",
            "How do you prioritize your tasks when working on multiple projects with tight deadlines?",
            "Describe a time you failed to meet a target. What did you learn?"
        ],
        "Hard": [
            "Where do you see yourself in five years? How does this role align with your long-term career vision?",
            "Describe a complex conflict you resolved inside a project team. What leadership principles did you apply?",
            "If you are given a task with completely undefined requirements by a client, how do you manage and execute it?"
        ]
    },
    "Mixed": {
        "Easy": [
            "What is the difference between a process and a thread, and how do they share memory?",
            "What are the four pillars of OOP? Explain encapsulation with an example.",
            "Explain the difference between primary keys and foreign keys in database tables."
        ],
        "Medium": [
            "Explain how a Hash Map handles collision resolution. What is the time complexity of retrieval in the worst case?",
            "Explain transaction isolation levels in DBMS. What is the difference between repeatable read and serializable?",
            "Tell me about a challenging technical bug you solved. What was your systematic approach?"
        ],
        "Hard": [
            "Explain how virtual memory pages are translated using page tables and TLB. What is a multi-level page table?",
            "How do you scale a database system for heavy write loads? Compare sharding, master-slave replication, and master-master replication.",
            "Explain the Liskov Substitution Principle. Show a code sample that violates LSP and explain how to fix it."
        ]
    }
}

KEYWORD_FEEDBACKS = {
    "array": "Arrays occupy contiguous memory, enabling O(1) index lookups, but shifting elements on inserts makes middle insertion O(N).",
    "linked list": "Linked lists use pointers, rendering random access O(N) but insertion/deletion at a known node O(1).",
    "hash": "Collision resolution (chaining vs open addressing) impacts efficiency. High load factors cause degradation.",
    "acid": "Consistency guarantees atomic transitions. Isolation levels manage concurrent transaction side-effects.",
    "index": "Indexes speed reads but slow writes due to B+ Tree balancing overhead.",
    "interface": "Interfaces define behavior contracts, supporting multiple inheritance structures.",
    "process": "Processes are isolated, while threads share the virtual memory of their parent process, requiring synchronization.",
    "deadlock": "Deadlocks occur if mutual exclusion, circular wait, hold-and-wait, and no-preemption are met simultaneously.",
    "handshake": "The TCP 3-way handshake syncs sequence numbers (SYN, SYN-ACK, ACK) to establish connection states."
}

class InterviewService:
    def __init__(
        self, 
        interview_repo: InterviewRepository, 
        doc_repo: DocumentRepository,
        doc_service: DocumentService,
        user_repo: UserRepository
    ):
        self.interview_repo = interview_repo
        self.doc_repo = doc_repo
        self.doc_service = doc_service
        self.user_repo = user_repo

    def call_llm_api(
        self, 
        system_prompt: str, 
        user_prompt: str, 
        gemini_key: Optional[str] = None, 
        openai_key: Optional[str] = None
    ) -> Optional[str]:
        """Call LLM APIs using provided overrides, config values, or env variables."""
        api_gemini_key = gemini_key or os.getenv("GEMINI_API_KEY") or settings.GEMINI_API_KEY
        api_openai_key = openai_key or os.getenv("OPENAI_API_KEY") or settings.OPENAI_API_KEY

        # Try Gemini first
        if api_gemini_key:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_gemini_key}"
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
                    "maxOutputTokens": 1000
                }
            }
            try:
                logger.info("Calling Gemini API...")
                response = requests.post(url, headers=headers, json=payload, timeout=15)
                if response.status_code == 200:
                    res_data = response.json()
                    text = res_data['candidates'][0]['content']['parts'][0]['text']
                    return text
                else:
                    logger.error(f"Gemini API returned status code {response.status_code}: {response.text}")
            except Exception as e:
                logger.error("Gemini API call failed", exc_info=True)

        # Try OpenAI
        if api_openai_key:
            url = "https://api.openai.com/v1/chat/completions"
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_openai_key}"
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
                logger.info("Calling OpenAI API...")
                response = requests.post(url, headers=headers, json=payload, timeout=15)
                if response.status_code == 200:
                    res_data = response.json()
                    text = res_data['choices'][0]['message']['content']
                    return text
                else:
                    logger.error(f"OpenAI API returned status code {response.status_code}: {response.text}")
            except Exception as e:
                logger.error("OpenAI API call failed", exc_info=True)

        return None

    def create_interview_session(
        self, 
        user_id: int, 
        session_data: schemas.SessionCreate
    ) -> models.InterviewSession:
        """Create a new mock interview session and populate its first question."""
        new_session = models.InterviewSession(
            user_id=user_id,
            topic=session_data.topic,
            difficulty=session_data.difficulty,
            duration_minutes=session_data.duration_minutes,
            status="started"
        )
        session = self.interview_repo.create_session(new_session)

        # Link uploaded documents
        if session_data.document_ids:
            for doc_id in session_data.document_ids:
                doc = self.doc_repo.get_by_id_and_user(doc_id, user_id)
                if doc:
                    doc.session_id = session.id
            self.doc_repo.commit()

        # Generate and save the first interviewer question
        logger.info("Initializing interview session", extra={"session_id": session.id, "topic": session.topic, "difficulty": session.difficulty})
        self._generate_next_message(session.id)
        
        return self.interview_repo.get_session_by_id(session.id)

    def get_interviews_for_user(self, user_id: int) -> List[models.InterviewSession]:
        """Fetch all mock interviews for a user."""
        return self.interview_repo.get_sessions_for_user(user_id)

    def get_interview_session(self, session_id: int, user_id: int) -> models.InterviewSession:
        """Fetch a specific interview session, ensuring user ownership."""
        session = self.interview_repo.get_session_by_id_and_user(session_id, user_id)
        if not session:
            logger.warning("Interview session not found or access denied", extra={"session_id": session_id, "user_id": user_id})
            raise EntityNotFoundError("Interview session not found")
        return session

    def get_interview_messages(self, session_id: int, user_id: int) -> List[models.Message]:
        """Fetch messages log for a specific session after checking ownership."""
        self.get_interview_session(session_id, user_id)
        return self.interview_repo.get_messages_by_session(session_id)

    def get_responses_for_session(self, session_id: int, user_id: int) -> List[models.Response]:
        """Fetch graded answers for an interview session."""
        self.get_interview_session(session_id, user_id)
        return self.interview_repo.get_responses_for_session(session_id)

    def respond_to_interview(
        self, 
        session_id: int, 
        user_id: int, 
        payload: schemas.MessageCreate,
        x_gemini_key: Optional[str] = None,
        x_openai_key: Optional[str] = None
    ) -> models.Message:
        """Process candidate's answer, evaluate/grade it dynamically, and generate the next interviewer question."""
        session = self.get_interview_session(session_id, user_id)
        
        if session.status == "completed":
            logger.warning("Attempted to respond to a completed interview", extra={"session_id": session_id})
            raise BusinessLogicError("This interview has already completed")

        # Save user response as a message
        user_msg = models.Message(
            session_id=session_id,
            sender="user",
            content=payload.content
        )
        self.interview_repo.create_message(user_msg)

        # Get latest active question to link response
        active_q = self.interview_repo.get_latest_question(session_id)
        if not active_q:
            # Fallback: create a mock question if somehow missing
            active_q = models.Question(
                session_id=session_id,
                question_text="Tell me about your technical skills.",
                difficulty_level=session.difficulty,
                order_index=1
            )
            self.interview_repo.create_question(active_q)

        # 1. Grade the current answer interactively
        eval_metrics = self._evaluate_single_response(
            session=session,
            question=active_q,
            answer_text=payload.content,
            code_content=payload.code_content,
            code_language=payload.code_language,
            gemini_key=x_gemini_key,
            openai_key=x_openai_key
        )

        # Save graded Response
        db_response = models.Response(
            session_id=session_id,
            question_id=active_q.id,
            answer_text=payload.content,
            code_content=payload.code_content,
            code_language=payload.code_language,
            
            score_correctness=eval_metrics.get("correctness", 0.0),
            score_communication=eval_metrics.get("communication", 0.0),
            score_technical_depth=eval_metrics.get("technical_depth", 0.0),
            score_confidence=eval_metrics.get("confidence", 0.0),
            score_problem_solving=eval_metrics.get("problem_solving", 0.0),
            score_optimization=eval_metrics.get("optimization", 0.0),
            score_overall=eval_metrics.get("overall", 0.0),
            
            strengths=json.dumps(eval_metrics.get("strengths", [])),
            weaknesses=json.dumps(eval_metrics.get("weaknesses", [])),
            suggestions=eval_metrics.get("suggestions", ""),
            
            time_complexity=eval_metrics.get("time_complexity", None),
            space_complexity=eval_metrics.get("space_complexity", None),
            optimal_explanation=eval_metrics.get("optimal_explanation", None)
        )
        self.interview_repo.create_response(db_response)

        # 2. Adjust next question difficulty level dynamically
        last_score = eval_metrics.get("overall", 70.0)
        next_difficulty = active_q.difficulty_level
        if last_score > 80.0:
            if active_q.difficulty_level == "Easy":
                next_difficulty = "Medium"
            elif active_q.difficulty_level == "Medium":
                next_difficulty = "Hard"
        elif last_score < 50.0:
            if active_q.difficulty_level == "Hard":
                next_difficulty = "Medium"
            elif active_q.difficulty_level == "Medium":
                next_difficulty = "Easy"

        # 3. Generate the next AI question/message
        self._generate_next_message(
            session_id=session_id,
            user_message=payload.content,
            next_difficulty=next_difficulty,
            gemini_key=x_gemini_key,
            openai_key=x_openai_key
        )

        # Fetch and return the latest AI message
        latest_ai_msg = self.interview_repo.get_latest_ai_message(session_id)
        if not latest_ai_msg:
            raise EntityNotFoundError("Failed to retrieve generated interviewer question")
            
        return latest_ai_msg

    def _evaluate_single_response(
        self, 
        session: models.InterviewSession,
        question: models.Question,
        answer_text: str,
        code_content: Optional[str] = None,
        code_language: Optional[str] = None,
        gemini_key: Optional[str] = None,
        openai_key: Optional[str] = None
    ) -> Dict[str, Any]:
        """Interactively grade a single response using the LLM (or robust local heuristics fallback)."""
        system_prompt = (
            "You are a Senior Principal Software Engineer grading a candidate's answer for a technical mock interview.\n"
            f"Question Asked: {question.question_text}\n"
            f"Question Difficulty: {question.difficulty_level}\n"
            f"Topic: {session.topic}\n\n"
            "Evaluate the response. If the candidate submitted code, evaluate the code correctness and optimizations.\n"
            "Provide response in STRICT JSON format with the following keys:\n"
            "1. 'correctness': A float between 0 and 100 for accuracy of facts/logic.\n"
            "2. 'communication': A float between 0 and 100 for structural clarity and articulation.\n"
            "3. 'technical_depth': A float between 0 and 100 for technical specifics, API/syntax correctness, and detailed concepts.\n"
            "4. 'confidence': A float between 0 and 100 based on tone and assertiveness.\n"
            "5. 'problem_solving': A float between 0 and 100 on how well they approached edge cases and constraints.\n"
            "6. 'optimization': A float between 0 and 100 (evaluate code complexity, space/time usage if code is provided).\n"
            "7. 'overall': A float between 0 and 100 (weighted average of the above).\n"
            "8. 'strengths': An array of strings detailing key positive points.\n"
            "9. 'weaknesses': An array of strings detailing errors, gaps in knowledge, or areas they missed.\n"
            "10. 'suggestions': A string offering advice on how to improve this specific answer.\n"
            "11. 'time_complexity': A string representing Big-O time complexity (e.g., 'O(N)') or null if not coding.\n"
            "12. 'space_complexity': A string representing Big-O space complexity (e.g., 'O(1)') or null if not coding.\n"
            "13. 'optimal_explanation': A short explanation of the optimal code solution, time, and space complexities.\n\n"
            "Output ONLY the JSON object. Do not include markdown blocks like ```json."
        )

        user_content = f"Candidate Answer: {answer_text}"
        if code_content:
            user_content += f"\nCandidate Code ({code_language}):\n{code_content}"

        api_response = self.call_llm_api(system_prompt, user_content, gemini_key, openai_key)
        
        if api_response:
            try:
                cleaned = api_response.strip()
                if cleaned.startswith("```json"):
                    cleaned = cleaned[7:]
                if cleaned.endswith("```"):
                    cleaned = cleaned[:-3]
                cleaned = cleaned.strip()
                return json.loads(cleaned)
            except Exception as e:
                logger.error("Failed to parse single response LLM JSON", exc_info=True, extra={"raw": api_response})

        # Heuristic Fallback
        words_count = len(answer_text.split())
        code_len = len(code_content.split()) if code_content else 0
        
        correctness = min(60.0 + (words_count / 3.0) + (10 if code_len > 0 else 0), 95.0)
        communication = min(65.0 + (words_count / 4.0), 94.0)
        tech_depth = min(50.0 + (10 if code_len > 0 else 0) + (words_count / 5.0), 92.0)
        confidence = min(70.0 + (words_count / 6.0), 95.0)
        prob_solving = min(60.0 + (15 if code_len > 0 else 0), 90.0)
        optimization = 80.0 if code_len > 0 else 0.0
        
        overall = round((correctness + communication + tech_depth + confidence + prob_solving + (optimization if code_len > 0 else correctness)) / (6 if code_len > 0 else 5), 1)

        matched_kws = [kw for kw in KEYWORD_FEEDBACKS.keys() if kw in answer_text.lower()]
        strengths = ["Gave a descriptive verbal explanation."]
        if code_len > 0:
            strengths.append(f"Wrote a functional code block in {code_language}.")
        
        weaknesses = []
        if words_count < 25:
            weaknesses.append("Response is too brief and lacks detail.")
        if code_len == 0 and session.topic in ["DSA", "DBMS"]:
            weaknesses.append("Did not provide an implementation snippet to substantiate the concept.")

        suggestions = "Focus on stating Big-O complexities directly and explaining trade-offs."
        if matched_kws:
            suggestions += f" Good mention of {', '.join(matched_kws)}."

        return {
            "correctness": correctness,
            "communication": communication,
            "technical_depth": tech_depth,
            "confidence": confidence,
            "problem_solving": prob_solving,
            "optimization": optimization,
            "overall": overall,
            "strengths": strengths,
            "weaknesses": weaknesses,
            "suggestions": suggestions,
            "time_complexity": "O(N)" if code_len > 0 else None,
            "space_complexity": "O(1)" if code_len > 0 else None,
            "optimal_explanation": "For coding queries, the optimal solution usually runs in linear time with minimal memory allocation." if code_len > 0 else None
        }

    def _generate_next_message(
        self, 
        session_id: int, 
        user_message: Optional[str] = None,
        next_difficulty: Optional[str] = None,
        gemini_key: Optional[str] = None,
        openai_key: Optional[str] = None
    ) -> str:
        """Internal worker method to manage interview step progression and LLM interaction."""
        session = self.interview_repo.get_session_by_id(session_id)
        if not session:
            raise EntityNotFoundError("Interview session not found")

        history = self.interview_repo.get_messages_by_session(session_id)
        message_count = len(history)
        
        # Calculate maximum questions based on interview length:
        # 15 mins -> 3 questions (6 turns: 3 AI, 3 User)
        # 30 mins -> 6 questions (12 turns)
        # 45 mins -> 9 questions (18 turns)
        questions_limit = 3
        if session.duration_minutes == 30:
            questions_limit = 6
        elif session.duration_minutes == 45:
            questions_limit = 9
            
        max_turns = questions_limit * 2

        # 1. Initial Question Generation (No candidate response yet)
        if message_count == 0 or not user_message:
            difficulty = session.difficulty
            topic_questions = TOPIC_QUESTIONS.get(session.topic, {}).get(difficulty, ["Explain key concepts in this topic."])
            initial_q = topic_questions[0]
            
            # Save message
            ai_msg = models.Message(session_id=session_id, sender="ai", content=initial_q)
            self.interview_repo.create_message(ai_msg)
            
            # Save question entity
            db_question = models.Question(
                session_id=session_id,
                question_text=initial_q,
                difficulty_level=difficulty,
                order_index=1
            )
            self.interview_repo.create_question(db_question)
            return initial_q

        # 2. Final turn completion check
        if len(history) >= max_turns:
            completion_msg = "The interview is now complete! Thank you for participating. Please click the 'Submit & Grade' button below to compile and view your comprehensive analytical scorecard."
            ai_msg = models.Message(session_id=session_id, sender="ai", content=completion_msg)
            self.interview_repo.create_message(ai_msg)
            return completion_msg

        # 3. Retrieve RAG Context
        rag_context = self.doc_service.get_rag_context(
            docs=session.documents or session.user.documents, 
            query=user_message
        )

        current_question_idx = (len(history) // 2) + 1
        active_diff = next_difficulty or session.difficulty

        system_prompt = (
            f"You are a professional technical interviewer conducting a mock interview on the topic '{session.topic}'.\n"
            f"Currently asking Question #{current_question_idx} at difficulty level '{active_diff}'.\n"
            "Provide a brief, realistic follow-up comment on the candidate's previous response, "
            "then ask the next technical question from the topic domain.\n"
            "If the topic involves coding/system design (DSA, DBMS, Mixed), formulate a code/query design prompt.\n"
            "Keep your response natural, conversational, professional, and concise. Do not display score metrics or answers.\n"
            f"RAG materials context: {rag_context if rag_context else 'None provided.'}"
        )

        ai_response = self.call_llm_api(system_prompt, user_message, gemini_key, openai_key)

        if not ai_response:
            # Simulated offline question matching fallback
            topic_questions = TOPIC_QUESTIONS.get(session.topic, {}).get(active_diff, ["Explain core aspects of the topic."])
            next_q = topic_questions[min(current_question_idx - 1, len(topic_questions) - 1)]

            user_msg_lower = user_message.lower()
            matched_feedbacks = []
            for kw, fb in KEYWORD_FEEDBACKS.items():
                if kw in user_msg_lower:
                    matched_feedbacks.append(fb)

            if matched_feedbacks:
                feedback_prefix = matched_feedbacks[0] + " "
            else:
                feedback_prefix = f"That is a good explanation of the core aspects of {session.topic}. Let's build on that. "

            ai_response = f"{feedback_prefix}For our next question: {next_q}"

        # Save AI response as message
        ai_msg = models.Message(session_id=session_id, sender="ai", content=ai_response)
        self.interview_repo.create_message(ai_msg)
        
        # Save Question entity
        db_question = models.Question(
            session_id=session_id,
            question_text=ai_response,
            difficulty_level=active_diff,
            order_index=current_question_idx
        )
        self.interview_repo.create_question(db_question)

        return ai_response

    def grade_interview(
        self, 
        session_id: int, 
        user_id: int,
        x_gemini_key: Optional[str] = None,
        x_openai_key: Optional[str] = None
    ) -> Dict[str, Any]:
        """Compile all graded responses, calculate overall metrics, save feedback report, and trigger analytics compile."""
        session = self.get_interview_session(session_id, user_id)
        responses = self.interview_repo.get_responses_for_session(session_id)

        if not responses:
            logger.warning("Attempted to grade a session with no responses", extra={"session_id": session_id})
            raise BusinessLogicError("No interview responses found to compile report.")

        # Compute average metrics
        count = len(responses)
        avg_correctness = sum(r.score_correctness for r in responses) / count
        avg_communication = sum(r.score_communication for r in responses) / count
        avg_tech_depth = sum(r.score_technical_depth for r in responses) / count
        avg_confidence = sum(r.score_confidence for r in responses) / count
        avg_prob_solving = sum(r.score_problem_solving for r in responses) / count
        avg_optimization = sum(r.score_optimization for r in responses) / count
        avg_overall = sum(r.score_overall for r in responses) / count

        # Build transcript string for LLM report summarization
        history = self.interview_repo.get_messages_by_session(session_id)
        transcript = [f"{m.sender.upper()}: {m.content}" for m in history]
        transcript_str = "\n".join(transcript)

        system_prompt = (
            "You are a Senior Technical Recruiter drafting a final mock interview report.\n"
            f"Review the transcript of the completed '{session.topic}' mock interview.\n"
            "Format a detailed markdown feedback report containing:\n"
            "1. '### Strengths': Bullets of what the candidate did best.\n"
            "2. '### Weaknesses': Bullets of major conceptual gaps or logic errors.\n"
            "3. '### Suggestions': Actionable advice on studying specific areas.\n"
            "4. '### Topics to Improve': Concrete topics they should study next.\n"
            "Output ONLY the raw markdown content."
        )

        api_response = self.call_llm_api(system_prompt, transcript_str, x_gemini_key, x_openai_key)
        
        if not api_response:
            # Fallback report compilation
            all_strengths = []
            all_weaknesses = []
            for r in responses:
                all_strengths.extend(json.loads(r.strengths))
                all_weaknesses.extend(json.loads(r.weaknesses))

            all_strengths = list(set(all_strengths))[:4]
            all_weaknesses = list(set(all_weaknesses))[:4]

            api_response = (
                f"### Strengths\n"
                + "\n".join([f"- {s}" for s in all_strengths])
                + f"\n\n### Weaknesses\n"
                + "\n".join([f"- {w}" for w in all_weaknesses])
                + f"\n\n### Suggestions\n"
                f"- Brush up on core definitions and focus on code syntax and edge-cases.\n"
                f"- Retake the mock interview on the same topic under a different difficulty setting.\n"
                f"\n### Topics to Improve\n"
                f"- Edge case analysis\n- Structural coding patterns\n- Optimal Big-O analysis"
            )

        report_data = {
            "score": round(avg_overall, 1),
            "correctness": round(avg_correctness, 1),
            "communication": round(avg_communication, 1),
            "technical_depth": round(avg_tech_depth, 1),
            "confidence": round(avg_confidence, 1),
            "problem_solving": round(avg_prob_solving, 1),
            "optimization": round(avg_optimization, 1),
            "breakdown": api_response,
            "suggested_study": f"Retake the interview with difficulty Hard to challenge your understanding of {session.topic}."
        }

        # Update Session
        session.score = report_data["score"]
        session.feedback_report = json.dumps(report_data)
        session.status = "completed"

        if history:
            time_diff = history[-1].timestamp - history[0].timestamp
            session.duration_seconds = max(int(time_diff.total_seconds()), 15)

        self.interview_repo.update_session(session)

        # 4. Trigger analytical record aggregation snapshot save
        self._update_user_analytics(user_id)

        logger.info("Session graded successfully", extra={"session_id": session_id, "score": session.score})
        return report_data

    def _update_user_analytics(self, user_id: int):
        """Aggregate completed sessions and write an updated UserAnalytics entry to PostgreSQL."""
        try:
            completed = self.interview_repo.get_completed_sessions_for_user(user_id)
            if not completed:
                return

            total_interviews = len(completed)
            
            # Fetch all responses to count total questions and calculate average correctness
            total_questions = 0
            correctness_sum = 0.0
            comm_sum = 0.0
            overall_sum = 0.0

            for s in completed:
                responses = self.interview_repo.get_responses_for_session(s.id)
                total_questions += len(responses)
                for r in responses:
                    correctness_sum += r.score_correctness
                    comm_sum += r.score_communication
                    overall_sum += r.score_overall

            avg_accuracy = (correctness_sum / total_questions) if total_questions > 0 else 0.0
            avg_comm = (comm_sum / total_questions) if total_questions > 0 else 0.0
            avg_score = (overall_sum / total_questions) if total_questions > 0 else 0.0

            # Calculate topic-wise and difficulty-wise averages
            topic_scores = {}
            diff_scores = {}
            for s in completed:
                if s.score is not None:
                    topic_scores.setdefault(s.topic, []).append(s.score)
                    diff_scores.setdefault(s.difficulty, []).append(s.score)

            topic_perf = {t: round(sum(v)/len(v), 1) for t, v in topic_scores.items()}
            diff_perf = {d: round(sum(v)/len(v), 1) for d, v in diff_scores.items()}

            # Save new snapshot
            analytics_record = models.UserAnalytics(
                user_id=user_id,
                interviews_completed=total_interviews,
                questions_attempted=total_questions,
                average_accuracy=round(avg_accuracy, 1),
                average_communication=round(avg_comm, 1),
                average_overall_score=round(avg_score, 1),
                topic_performance=json.dumps(topic_perf),
                difficulty_performance=json.dumps(diff_perf)
            )
            self.user_repo.create_analytics(analytics_record)
            logger.info(f"User analytics snapshot updated for user_id: {user_id}")
        except Exception as e:
            logger.error(f"Failed to update user analytics: {e}", exc_info=True)

    def get_analytics_summary(self, user_id: int) -> schemas.AnalyticsSummary:
        """Compute/retrieve aggregated user metrics, daily history, and trend graphs."""
        sessions = self.interview_repo.get_completed_sessions_for_user(user_id)
        latest_snap = self.user_repo.get_latest_analytics(user_id)
        
        topics = ["DSA", "DBMS", "OOP", "OS", "CN", "HR", "Mixed"]
        
        if len(sessions) == 0:
            return schemas.AnalyticsSummary(
                total_interviews=0,
                total_questions_attempted=0,
                average_accuracy=0.0,
                average_score=0.0,
                topic_breakdown={t: 0.0 for t in topics},
                difficulty_breakdown={"Easy": 0.0, "Medium": 0.0, "Hard": 0.0},
                score_history=[],
                recent_sessions=[]
            )

        # Parse from snapshot if exists, else compute dynamically
        if latest_snap:
            topic_breakdown = json.loads(latest_snap.topic_performance)
            difficulty_breakdown = json.loads(latest_snap.difficulty_performance)
            
            # Fill missing topics
            for t in topics:
                topic_breakdown.setdefault(t, 0.0)
            for d in ["Easy", "Medium", "Hard"]:
                difficulty_breakdown.setdefault(d, 0.0)

            total_q = latest_snap.questions_attempted
            avg_accuracy = latest_snap.average_accuracy
            avg_score = latest_snap.average_overall_score
        else:
            # Fallback dynamic calculation
            topic_scores = {}
            diff_scores = {}
            total_q = 0
            correctness_sum = 0.0
            overall_sum = 0.0
            
            for s in sessions:
                responses = self.interview_repo.get_responses_for_session(s.id)
                total_q += len(responses)
                for r in responses:
                    correctness_sum += r.score_correctness
                    overall_sum += r.score_overall

                if s.score is not None:
                    topic_scores.setdefault(s.topic, []).append(s.score)
                    diff_scores.setdefault(s.difficulty, []).append(s.score)

            topic_breakdown = {t: round(sum(v)/len(v), 1) if t in topic_scores else 0.0 for t in topics}
            difficulty_breakdown = {d: round(sum(v)/len(v), 1) if d in diff_scores else 0.0 for d in ["Easy", "Medium", "Hard"]}
            avg_accuracy = round(correctness_sum / total_q, 1) if total_q > 0 else 0.0
            avg_score = round(overall_sum / total_q, 1) if total_q > 0 else 0.0

        # Construct score history over time
        score_history = []
        sorted_sessions = sorted(sessions, key=lambda x: x.created_at)
        for s in sorted_sessions:
            score_history.append({
                "date": s.created_at.strftime("%b %d"),
                "score": s.score,
                "topic": s.topic
            })

        recent_sessions = self.interview_repo.get_recent_sessions_for_user(user_id)
        recent_schemas = [
            schemas.SessionOut.from_orm(s) for s in recent_sessions
        ]

        return schemas.AnalyticsSummary(
            total_interviews=len(sessions),
            total_questions_attempted=total_q,
            average_accuracy=avg_accuracy,
            average_score=avg_score,
            topic_breakdown=topic_breakdown,
            difficulty_breakdown=difficulty_breakdown,
            score_history=score_history,
            recent_sessions=recent_schemas
        )
