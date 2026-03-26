from __future__ import annotations

from difflib import SequenceMatcher


def _norm(value: str) -> str:
    return "".join(ch for ch in value.lower() if ch.isalnum())


def resolve_identity(candidate: str, contributors: list[dict], threshold: float = 0.86) -> dict | None:
    normalized = _norm(candidate)

    for contributor in contributors:
        values = [
            contributor.get("username", ""),
            contributor.get("display_name", ""),
            contributor.get("email", ""),
            *contributor.get("aliases", []),
        ]
        if any(_norm(value) == normalized for value in values if value):
            return contributor

    best_match = None
    best_ratio = 0.0
    for contributor in contributors:
        values = [
            contributor.get("username", ""),
            contributor.get("display_name", ""),
            *contributor.get("aliases", []),
        ]
        for value in values:
            if not value:
                continue
            ratio = SequenceMatcher(None, normalized, _norm(value)).ratio()
            if ratio > best_ratio:
                best_ratio = ratio
                best_match = contributor

    if best_ratio >= threshold:
        return best_match
    return None
