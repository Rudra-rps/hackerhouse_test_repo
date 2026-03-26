from backend.app.leaderboard import project_leaderboard


def test_leaderboard_increments_score() -> None:
    events = [
        {"idempotency_key": "evt-1", "actor_id": "alicejohnson", "event_type": "pr_opened"},
        {"idempotency_key": "evt-2", "actor_id": "alicejohnson", "event_type": "push"},
    ]

    leaderboard = project_leaderboard(events)

    assert leaderboard == [{"actor_id": "alicejohnson", "score": 7}]


def test_leaderboard_ignores_duplicate_events() -> None:
    events = [
        {"idempotency_key": "evt-1", "actor_id": "alicejohnson", "event_type": "pr_opened"},
        {"idempotency_key": "evt-1", "actor_id": "alicejohnson", "event_type": "pr_opened"},
    ]

    leaderboard = project_leaderboard(events)

    assert leaderboard == [{"actor_id": "alicejohnson", "score": 5}]
