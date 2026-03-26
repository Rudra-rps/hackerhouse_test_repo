from __future__ import annotations

ROUTES = {
    "pr_opened": ("floor2", "pull_request_room"),
    "issue_opened": ("floor1", "issues_room"),
    "push": ("floor3", "commits_room"),
}


def route(event_type: str) -> tuple[str, str]:
    return ROUTES.get(event_type, ("lobby", "general_room"))
