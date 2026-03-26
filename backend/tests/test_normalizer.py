from backend.app.normalizer import normalize_event


def test_normalize_pull_request_event(sample_payload: dict) -> None:
    normalized = normalize_event(sample_payload)

    assert normalized["event_type"] == "pr_opened"
    assert normalized["actor"] == "alice"
    assert normalized["repo"] == "hackerhouse"
    assert normalized["resource_id"] == "101"
    assert len(normalized["idempotency_key"]) == 64
