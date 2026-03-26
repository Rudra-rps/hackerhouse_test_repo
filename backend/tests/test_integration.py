from __future__ import annotations

import sqlite3


def test_webhook_updates_db_and_websocket(client, sample_payload: dict) -> None:
    with client.websocket_connect("/ws") as websocket:
        snapshot = websocket.receive_json()
        assert snapshot == {"type": "snapshot", "leaderboard": []}

        response = client.post("/webhook/github", json=sample_payload)
        assert response.status_code == 200
        body = response.json()
        assert body["status"] == "processed"
        assert body["inserted"] is True
        assert body["leaderboard"] == [{"actor_id": "alicejohnson", "score": 5}]

        broadcast = websocket.receive_json()
        assert broadcast["type"] == "event"
        assert broadcast["event_type"] == "pr_opened"
        assert broadcast["actor_id"] == "alicejohnson"
        assert broadcast["room"] == {"floor": "floor2", "name": "pull_request_room"}
        assert broadcast["leaderboard"] == [{"actor_id": "alicejohnson", "score": 5}]


def test_duplicate_webhook_is_idempotent(client, sample_payload: dict) -> None:
    first = client.post("/webhook/github", json=sample_payload)
    second = client.post("/webhook/github", json=sample_payload)

    assert first.status_code == 200
    assert second.status_code == 200
    assert second.json()["status"] == "duplicate"
    assert second.json()["inserted"] is False

    db_path = client.app.state.storage.db_path
    with sqlite3.connect(db_path) as connection:
        event_count = connection.execute("SELECT COUNT(*) FROM events").fetchone()[0]
        score = connection.execute(
            "SELECT score FROM leaderboard WHERE actor_id = ?",
            ("alicejohnson",),
        ).fetchone()[0]

    assert event_count == 1
    assert score == 5
