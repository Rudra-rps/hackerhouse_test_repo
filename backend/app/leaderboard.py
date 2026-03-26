from __future__ import annotations

POINTS = {
    "pr_opened": 5,
    "issue_opened": 3,
    "push": 2,
}


def score_for(event_type: str) -> int:
    return POINTS.get(event_type, 1)


def project_leaderboard(events: list[dict]) -> list[dict]:
    scores: dict[str, int] = {}
    seen: set[str] = set()

    for event in events:
        key = event["idempotency_key"]
        if key in seen:
            continue
        seen.add(key)
        actor_id = event["actor_id"]
        scores[actor_id] = scores.get(actor_id, 0) + score_for(event["event_type"])

    leaderboard = [{"actor_id": actor_id, "score": score} for actor_id, score in scores.items()]
    leaderboard.sort(key=lambda row: (-row["score"], row["actor_id"]))
    return leaderboard
