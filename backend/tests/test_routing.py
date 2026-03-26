from backend.app.routing import route


def test_route_pull_request_event() -> None:
    assert route("pr_opened") == ("floor2", "pull_request_room")


def test_route_unknown_event() -> None:
    assert route("release_published") == ("lobby", "general_room")
