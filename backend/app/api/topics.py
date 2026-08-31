from fastapi import APIRouter
from typing import List, Dict, Any

router = APIRouter(prefix="/topics", tags=["Topics"])

TOPIC_METADATA = [
    {
        "id": "DSA",
        "name": "Data Structures & Algorithms",
        "description": "Arrays, Trees, Graphs, DP, Two Pointers, Heaps, and Big-O Complexity.",
        "icon": "Code2",
        "color": "from-blue-500 to-cyan-400",
        "questionCount": 120,
        "keySkills": ["Algorithm Optimization", "Dynamic Programming", "Graph Traversal", "Recursion"]
    },
    {
        "id": "DBMS",
        "name": "Database Management Systems",
        "description": "ACID properties, B+ Tree Indexing, SQL Optimization, Transactions, Normalization.",
        "icon": "Database",
        "color": "from-emerald-500 to-teal-400",
        "questionCount": 85,
        "keySkills": ["B+ Trees", "Isolation Levels", "Query Optimization", "Normalization"]
    },
    {
        "id": "OOP",
        "name": "Object-Oriented Programming",
        "description": "Encapsulation, Polymorphism, SOLID Principles, and GoF Design Patterns.",
        "icon": "Box",
        "color": "from-purple-500 to-indigo-400",
        "questionCount": 70,
        "keySkills": ["SOLID", "Design Patterns", "Polymorphism", "Clean Architecture"]
    },
    {
        "id": "OS",
        "name": "Operating Systems",
        "description": "Processes vs Threads, Concurrency, Deadlocks, Virtual Memory, and Scheduling.",
        "icon": "Cpu",
        "color": "from-amber-500 to-orange-400",
        "questionCount": 90,
        "keySkills": ["Virtual Memory", "Deadlocks", "Synchronization", "Context Switching"]
    },
    {
        "id": "NETWORKS",
        "name": "Computer Networks",
        "description": "OSI & TCP/IP models, TCP 3-way handshake, DNS, HTTP/1/2/3, and WebSockets.",
        "icon": "Network",
        "color": "from-rose-500 to-pink-400",
        "questionCount": 75,
        "keySkills": ["TCP/IP", "HTTP/3 & QUIC", "DNS Resolution", "TLS/SSL"]
    }
]

@router.get("", response_model=List[Dict[str, Any]])
async def get_topics():
    return TOPIC_METADATA
