from __future__ import annotations

import json
import sys
from uuid import uuid4
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app import create_app


@pytest.fixture
def contributors() -> list[dict]:
    path = Path(__file__).parent / "data" / "contributors.json"
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.fixture
def sample_payload() -> dict:
    return {
        "action": "opened",
        "pull_request": {"id": 101, "title": "Improve leaderboard"},
        "repository": {"name": "hackerhouse"},
        "sender": {"login": "alice", "id": 1},
    }


@pytest.fixture
def client(contributors: list[dict]) -> TestClient:
    runtime_dir = ROOT / "backend" / "tests" / "runtime"
    runtime_dir.mkdir(parents=True, exist_ok=True)
    db_path = runtime_dir / f"events-{uuid4().hex}.db"
    app = create_app(str(db_path), contributors)
    with TestClient(app) as test_client:
        yield test_client
