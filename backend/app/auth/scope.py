"""Helpers that let retrieval code apply the current user's department scope.

When authentication is disabled (stand-alone retrieval service) every helper is a
no-op, so the retrieval modules behave exactly as before.
"""
from __future__ import annotations

from flask import g, has_request_context

from .policy import Principal


def current_principal() -> Principal | None:
    if not has_request_context():
        return None
    return getattr(g, "principal", None)


def scope_is_restricted() -> bool:
    """True when a signed-in user may see only part of the published archive."""
    principal = current_principal()
    if principal is None:
        return False
    return not getattr(g, "scope_unrestricted", False)


def allowed_video_ids() -> list[str] | None:
    """Video identifiers for a vector-store pre-filter, or ``None`` for no filter."""
    if not scope_is_restricted():
        return None
    return sorted(current_principal().video_ids)


def qdrant_scope_condition():
    """A Qdrant ``FieldCondition`` restricting ``video_id`` to the permitted videos."""
    ids = allowed_video_ids()
    if ids is None:
        return None
    from qdrant_client.http.models import FieldCondition, MatchAny

    # An empty scope must match nothing; a sentinel id keeps the filter valid.
    return FieldCondition(key="video_id", match=MatchAny(any=ids or ["__no_access__"]))


def is_video_allowed(video_id: object) -> bool:
    principal = current_principal()
    if principal is None:
        return True
    return principal.may_access_video(video_id)
