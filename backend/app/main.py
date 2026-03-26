from __future__ import annotations

from fastapi import FastAPI, WebSocket, WebSocketDisconnect

from .identity import resolve_identity
from .normalizer import normalize_event
from .routing import route
from .storage import EventStorage


class ConnectionHub:
    def __init__(self) -> None:
        self.active: set[WebSocket] = set()

    async def connect(self, websocket: WebSocket, snapshot: list[dict]) -> None:
        await websocket.accept()
        self.active.add(websocket)
        await websocket.send_json({"type": "snapshot", "leaderboard": snapshot})

    def disconnect(self, websocket: WebSocket) -> None:
        self.active.discard(websocket)

    async def broadcast(self, message: dict) -> None:
        stale: list[WebSocket] = []
        for websocket in self.active:
            try:
                await websocket.send_json(message)
            except RuntimeError:
                stale.append(websocket)
        for websocket in stale:
            self.disconnect(websocket)


def create_app(db_path: str, contributors: list[dict]) -> FastAPI:
    app = FastAPI()
    app.state.storage = EventStorage(db_path)
    app.state.contributors = contributors
    app.state.hub = ConnectionHub()

    @app.get("/health")
    async def health() -> dict:
        return {"status": "ok"}

    @app.post("/webhook/github")
    async def github_webhook(payload: dict) -> dict:
        normalized = normalize_event(payload)
        contributor = resolve_identity(normalized["actor"], app.state.contributors)
        actor_id = contributor["username"] if contributor else normalized["actor"]
        room_floor, room_name = route(normalized["event_type"])
        stored_event = {
            **normalized,
            "actor_id": actor_id,
            "room_floor": room_floor,
            "room_name": room_name,
        }
        inserted = app.state.storage.record_event(stored_event)
        leaderboard = app.state.storage.leaderboard()
        if inserted:
            await app.state.hub.broadcast(
                {
                    "type": "event",
                    "event_type": normalized["event_type"],
                    "actor_id": actor_id,
                    "room": {"floor": room_floor, "name": room_name},
                    "leaderboard": leaderboard,
                }
            )
            return {"status": "processed", "inserted": True, "leaderboard": leaderboard}
        return {
            "status": "duplicate",
            "inserted": False,
            "idempotency_key": normalized["idempotency_key"],
            "leaderboard": leaderboard,
        }

    @app.websocket("/ws")
    async def websocket_endpoint(websocket: WebSocket) -> None:
        await app.state.hub.connect(websocket, app.state.storage.leaderboard())
        try:
            while True:
                await websocket.receive_text()
        except WebSocketDisconnect:
            app.state.hub.disconnect(websocket)

    return app
