"""Normalize already-hashed identity tokens. Never store raw email/phone."""

from __future__ import annotations

import re

_HEX = re.compile(r"^[0-9a-f]{64}$")
_PREFIX = "sha256:"


class IdentityTokenError(Exception):
    """Token is not a hashed identity (raw PII is rejected)."""


def normalize_token(raw: str | None) -> str | None:
    if raw is None:
        return None
    token = raw.strip().lower()
    if not token:
        return None
    if "@" in token or token.startswith("+") or token.replace(" ", "").isdigit():
        raise IdentityTokenError("refusing raw email/phone; fixtures must be hashed")
    if token.startswith(_PREFIX):
        hexpart = token[len(_PREFIX) :]
    else:
        hexpart = token
    if not _HEX.match(hexpart):
        raise IdentityTokenError(f"identity token must be sha256 hex, got {raw!r}")
    return f"{_PREFIX}{hexpart}"


def token_kind(token: str) -> str:
    """Fixtures tag kind in payload; default to 'hashed'."""
    if token.startswith(_PREFIX):
        return "hash"
    return "unknown"
