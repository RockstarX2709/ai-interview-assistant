import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.database import init_db

@pytest.mark.asyncio
async def test_auth_and_session_flow():
    await init_db()
    
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Test Demo Login
        demo_resp = await client.post("/api/auth/demo")
        assert demo_resp.status_code == 200
        token_data = demo_resp.json()
        assert "access_token" in token_data
        token = token_data["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # 2. Test Get Me
        me_resp = await client.get("/api/auth/me", headers=headers)
        assert me_resp.status_code == 200
        assert me_resp.json()["email"] == "demo.candidate@interview.ai"

        # 3. Test Topics Endpoint
        topics_resp = await client.get("/api/topics")
        assert topics_resp.status_code == 200
        topics = topics_resp.json()
        assert len(topics) == 5

        # 4. Test Create Session (DSA)
        session_payload = {
            "topic": "DSA",
            "difficulty": "MID",
            "mode": "MOCK_INTERVIEW"
        }
        create_resp = await client.post("/api/sessions", json=session_payload, headers=headers)
        assert create_resp.status_code == 200
        session_data = create_resp.json()
        session_id = session_data["id"]
        assert session_data["topic"] == "DSA"
        assert len(session_data["messages"]) == 1
        assert session_data["messages"][0]["role"] == "ai"

        # 5. Send Candidate Message
        msg_payload = {
            "content": "To implement LRU Cache in O(1), I will use a Doubly Linked List and a Hash Map.",
            "code_snippet": "class LRUCache:\n    def __init__(self, cap):\n        self.map = {}\n        self.cap = cap",
            "language": "python"
        }
        msg_resp = await client.post(f"/api/sessions/{session_id}/messages", json=msg_payload, headers=headers)
        assert msg_resp.status_code == 200
        ai_reply = msg_resp.json()
        assert ai_reply["role"] == "ai"
        assert len(ai_reply["content"]) > 0

        # 6. End and Evaluate Session
        eval_resp = await client.post(f"/api/sessions/{session_id}/evaluate", headers=headers)
        assert eval_resp.status_code == 200
        evaluation = eval_resp.json()
        assert "overall_score" in evaluation
        assert "grade" in evaluation
        assert len(evaluation["strengths"]) > 0

        # 7. List Sessions
        list_resp = await client.get("/api/sessions", headers=headers)
        assert list_resp.status_code == 200
        sessions_list = list_resp.json()
        assert len(sessions_list) >= 1
        assert sessions_list[0]["id"] == session_id
