"""Request authentication, permission checks, and response scope filtering.

Enforcement points (Chapter 5, security design):
1. ``before_request`` authenticates the token, reloads the account and grants, checks
   the permission required by the endpoint, and rejects explicit references to videos
   outside the user's departments.
2. Retrieval code reads the scope through ``app.auth.scope`` to pre-filter vector
   queries.
3. ``after_request`` removes any out-of-scope item from JSON responses, so metadata
   endpoints cannot leak records even if a controller forgets to filter.
"""
from __future__ import annotations

import json

import jwt
from flask import current_app, g, jsonify, request

from . import store
from .policy import (
    COLLECTION_MANAGE,
    MEDIA_VIEW,
    SEARCH,
    USER_MANAGE,
    collection_of,
    video_id_from_lv,
)
from .security import decode_token

PUBLIC_PATHS = {"/auth/login", "/health/app", "/health/db1", "/health/db2"}
AUTHENTICATED_ONLY = {"/auth/me", "/auth/logout", "/auth/media", "/collections"}

# Longest matching prefix wins.
PERMISSION_PREFIXES = [
    ("/admin/collections", COLLECTION_MANAGE),
    ("/admin/departments", None),  # read by archive managers, written by administrators
    ("/admin", USER_MANAGE),
    ("/search/frame", MEDIA_VIEW),
    ("/search", SEARCH),
]


def _error(status: int, code: str, message: str):
    return jsonify({"ok": False, "error": message, "code": code}), status


def _token_from_request() -> str | None:
    header = request.headers.get("Authorization", "")
    if header.lower().startswith("bearer "):
        return header[7:].strip() or None
    return request.cookies.get(current_app.config["AUTH_COOKIE_NAME"]) or None


def _required_permission(path: str):
    for prefix, permission in PERMISSION_PREFIXES:
        if path == prefix or path.startswith(prefix + "/"):
            return prefix, permission
    return None, None


def _referenced_videos() -> set[str]:
    """Video identifiers that a request names explicitly (body, form, or query)."""
    found: set[str] = set()
    sources = [request.args, request.form]
    body = request.get_json(silent=True)
    if isinstance(body, dict):
        sources.append(body)
    for src in sources:
        vid = src.get("video_id")
        if isinstance(vid, str) and vid:
            found.add(vid)
        lv = video_id_from_lv(src.get("L"), src.get("V"))
        if lv:
            found.add(lv)
    return found


def authenticate():
    if not current_app.config.get("AUTH_ENABLED"):
        return None
    if request.method == "OPTIONS" or request.path in PUBLIC_PATHS:
        return None

    token = _token_from_request()
    if not token:
        return _error(401, "unauthenticated", "Sign in to continue.")
    try:
        claims = decode_token(token, current_app.config["JWT_SECRET"])
    except jwt.ExpiredSignatureError:
        return _error(401, "session_expired", "Your session has expired. Sign in again.")
    except jwt.InvalidTokenError:
        return _error(401, "unauthenticated", "Invalid session. Sign in again.")

    try:
        db = store.get_db()
        user = store.find_user(db, claims.get("sub"))
        if user is None or user.get("status") != store.ACTIVE:
            return _error(401, "account_inactive", "This account is not active.")
        principal = store.build_principal(db, user)
        registered = store.all_collection_ids(db)
    except Exception:  # policy store unavailable -> default deny
        current_app.logger.exception("Access policy could not be evaluated")
        return _error(503, "policy_unavailable", "Access policy is unavailable. Try again later.")

    g.principal = principal
    g.scope_unrestricted = bool(registered) and registered <= principal.collections

    if request.path in AUTHENTICATED_ONLY:
        return None
    prefix, permission = _required_permission(request.path)
    if prefix is None:
        return _error(403, "forbidden", "You do not have permission for this operation.")
    if prefix == "/admin/departments":
        allowed = principal.can(USER_MANAGE) or (request.method == "GET" and principal.can(COLLECTION_MANAGE))
        if not allowed:
            return _error(403, "forbidden", "You do not have permission for this operation.")
    elif permission and not principal.can(permission):
        return _error(403, "forbidden", "You do not have permission for this operation.")

    if prefix in ("/search", "/search/frame"):
        denied = [v for v in _referenced_videos() if not principal.may_access_video(v)]
        if denied:
            return _error(403, "out_of_scope", "This video is outside your departments.")
    return None


def _filter_value(value, principal):
    """Recursively drop dict items whose ``video_id`` is outside the scope."""
    removed = 0
    if isinstance(value, list):
        kept = []
        for item in value:
            if isinstance(item, dict) and "video_id" in item and not principal.may_access_video(item.get("video_id")):
                removed += 1
                continue
            new_item, sub_removed = _filter_value(item, principal)
            removed += sub_removed
            kept.append(new_item)
        return kept, removed
    if isinstance(value, dict):
        out = {}
        for key, item in value.items():
            new_item, sub_removed = _filter_value(item, principal)
            removed += sub_removed
            out[key] = new_item
        if removed and isinstance(out.get("count"), int):
            for key in ("results", "frames", "segments", "items"):
                if isinstance(out.get(key), list):
                    out["count"] = len(out[key])
                    break
        return out, removed
    return value, 0


def filter_response(response):
    principal = getattr(g, "principal", None)
    if (
        principal is None
        or getattr(g, "scope_unrestricted", False)
        or not request.path.startswith("/search")
        or response.status_code != 200
        or not response.is_json
    ):
        return response
    payload = response.get_json(silent=True)
    if payload is None:
        return response
    filtered, removed = _filter_value(payload, principal)
    if removed:
        response.set_data(json.dumps(filtered, ensure_ascii=False))
        response.headers["X-Scope-Filtered"] = str(removed)
    return response


def media_decision(original_uri: str):
    """Decision for the gateway's media sub-request: is the keyframe in scope?"""
    principal = getattr(g, "principal", None)
    if principal is None:  # auth disabled
        return True
    if not principal.can(MEDIA_VIEW):
        return False
    # /frames/<anything>/<video_id>/<frame>.webp -- find the first path segment that
    # names a known collection.
    for part in (original_uri or "").split("?")[0].split("/"):
        if collection_of(part):
            return principal.may_access_video(part)
    return False


def init_auth(app) -> None:
    if app.config.get("AUTH_ENABLED") and not app.config.get("JWT_SECRET"):
        raise RuntimeError("AUTH_ENABLED=true requires JWT_SECRET")
    app.before_request(authenticate)
    app.after_request(filter_response)
