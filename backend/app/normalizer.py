from __future__ import annotations

from hashlib import sha256


def _event_type(payload: dict) -> str:
    if "pull_request" in payload:
        return f"pr_{payload.get('action', 'unknown')}"
    if "issue" in payload:
        return f"issue_{payload.get('action', 'unknown')}"
    if "commits" in payload:
        return "push"
    return payload.get("event_type", "unknown")


def _resource_id(payload: dict) -> str:
    if "pull_request" in payload:
        return str(payload["pull_request"].get("id", "unknown"))
    if "issue" in payload:
        return str(payload["issue"].get("id", "unknown"))
    if "head_commit" in payload:
        return str(payload["head_commit"].get("id", "unknown"))
    return str(payload.get("id", "unknown"))


def normalize_event(payload: dict, source: str = "github") -> dict:
    actor = payload.get("sender", {})
    event_type = _event_type(payload)
    resource_id = _resource_id(payload)
    digest_input = f"{source}:{event_type}:{resource_id}:{actor.get('login', 'unknown')}"
    return {
        "source": source,
        "event_type": event_type,
        "resource_id": resource_id,
        "actor": actor.get("login", "unknown"),
        "repo": payload.get("repository", {}).get("name", "unknown"),
        "payload": payload,
        "idempotency_key": sha256(digest_input.encode("utf-8")).hexdigest(),
    }
