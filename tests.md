🧪 1. Unit Tests (pytest)
✅ Where to run:
Local machine (primary)
Inside your backend folder
pytest
📦 What to test here:
Event normalization
Identity resolver
Room routing
Leaderboard projection
🧠 Setup tip:

Structure like:

backend/
  app/
  tests/
    test_normalizer.py
    test_identity.py
    test_routing.py
🔗 2. Integration Tests (full pipeline)
✅ Where to run:
Local FastAPI server running
Use:
pytest + httpx OR
curl OR
Postman
🔥 What you simulate:
Flow:
Webhook → FastAPI → DB → WebSocket
🧪 How to test:
Step 1: Run backend
uvicorn main:app --reload
Step 2: Send webhook manually
curl -X POST http://localhost:8000/webhook/github \
  -H "X-Hub-Signature-256: valid_signature" \
  -d '{...payload...}'
Step 3: Check:
DB updated ✅
WebSocket message received ✅
💡 Better (pro-level):

Use httpx.AsyncClient inside pytest for full-chain test.

⚡ 3. WebSocket Testing
✅ Where to run:
Browser (frontend)
OR Python client
🧪 Simple test:
import websockets
import asyncio

async def test_ws():
    async with websockets.connect("ws://localhost:8000/ws") as ws:
        msg = await ws.recv()
        print(msg)

asyncio.run(test_ws())
✅ What to verify:
snapshot on connect
updates after events
reconnect behavior
🚀 4. Load Testing (locust)
✅ Where to run:
Locally first
Optionally on cloud VM later
🧪 Setup:
pip install locust
Example locustfile.py:
from locust import User, task, between

class WebSocketUser(User):
    wait_time = between(1, 2)

    @task
    def connect(self):
        self.client.get("/health")

👉 For WebSockets, you may use:

locust-plugins
or simulate event load via HTTP + observe WS
🎯 Your targets:
200 clients
50 events/min
<200ms latency
💡 Where to measure latency:

Inside backend:

start = time.time()
await hub.broadcast(msg)
latency = time.time() - start
🗃️ 5. SQLite / Idempotency Testing
✅ Where:
Local DB (SQLite file)
🧪 How:

Send same webhook twice:

curl ... (same payload)
curl ... (same payload)

Check:

SELECT COUNT(*) FROM events WHERE idempotency_key=...

👉 Should be 1

🧠 6. Identity Resolver Testing
✅ Where:
Unit tests (pytest)
🧪 Use:
your real 30 contributor dataset

Test cases:

exact match
fuzzy match
no match
🏠 7. Room Routing Testing
✅ Where:
Unit test
🧪 Example:
assert route("pr_opened") == ("floor2", "pull_request_room")
📊 8. Leaderboard Testing
✅ Where:
Unit + integration
🧪 Verify:
score increments
no double counting
correct updates
📍 Summary (what runs where)
Test Type	Where
Unit tests	pytest (local)
Integration tests	local FastAPI + HTTP
WebSocket tests	browser / python client
Load tests	locust (local/cloud)
DB tests	SQLite (local)
Identity tests	pytest
Routing tests	pytest
Leaderboard tests	pytest
🔥 What you should add to proposal (important)

Add this 2-line clarity:

All tests are executed locally using pytest for unit and integration testing, with locust used for load testing. WebSocket behavior is validated using both browser clients and automated test scripts.

🏁 Final insight

Your testing strategy is already very strong on paper.

Now you also have:

real execution plan
actual tools
clear environments

👉 This makes your proposal:

not just “designed well” but “actually buildable”