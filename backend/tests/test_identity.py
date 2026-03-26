from backend.app.identity import resolve_identity


def test_resolve_identity_exact_match(contributors: list[dict]) -> None:
    resolved = resolve_identity("alicejohnson", contributors)

    assert resolved is not None
    assert resolved["username"] == "alicejohnson"


def test_resolve_identity_alias_match(contributors: list[dict]) -> None:
    resolved = resolve_identity("ajohnson", contributors)

    assert resolved is not None
    assert resolved["username"] == "alicejohnson"


def test_resolve_identity_fuzzy_match(contributors: list[dict]) -> None:
    resolved = resolve_identity("Alic Jonson", contributors)

    assert resolved is not None
    assert resolved["username"] == "alicejohnson"


def test_resolve_identity_no_match(contributors: list[dict]) -> None:
    resolved = resolve_identity("unknown-user", contributors)

    assert resolved is None
