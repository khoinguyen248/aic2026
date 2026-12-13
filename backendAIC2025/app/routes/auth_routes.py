"""Sign-in, sign-out, current user, and the media authorization sub-request."""
from flask import Blueprint, current_app, g, jsonify, request

from ..auth import store
from ..auth.middleware import media_decision
from ..auth.security import create_token, verify_password

auth_bp = Blueprint("auth", __name__)

_GENERIC_FAILURE = "Invalid username or password."


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    username = str(data.get("username") or "").strip().lower()
    password = str(data.get("password") or "")
    if not username or not password:
        return jsonify({"ok": False, "error": "Username and password are required.", "code": "invalid_input"}), 400

    db = store.get_db()
    user = store.find_user(db, username)
    if user is None or not verify_password(password, user.get("password_hash")):
        current_app.logger.info("Sign-in failed for %r", username)
        return jsonify({"ok": False, "error": _GENERIC_FAILURE, "code": "invalid_credentials"}), 401
    if user.get("status") != store.ACTIVE:
        current_app.logger.info("Sign-in refused for disabled account %r", username)
        return jsonify({"ok": False, "error": _GENERIC_FAILURE, "code": "invalid_credentials"}), 401

    token, expires_at = create_token(
        user["username"], user.get("role", ""),
        current_app.config["JWT_SECRET"], current_app.config["JWT_EXPIRES_HOURS"],
    )
    db[store.USERS].update_one({"_id": user["_id"]}, {"$set": {"last_login_at": store.now()}})
    principal = store.build_principal(db, user)

    response = jsonify({
        "ok": True,
        "token": token,
        "expires_at": expires_at.isoformat(),
        "user": principal.to_public(),
    })
    # The cookie lets <img> requests for keyframes carry the session to the gateway.
    response.set_cookie(
        current_app.config["AUTH_COOKIE_NAME"], token,
        max_age=int(current_app.config["JWT_EXPIRES_HOURS"] * 3600),
        httponly=True, samesite="Strict", secure=current_app.config["AUTH_COOKIE_SECURE"], path="/",
    )
    return response, 200


@auth_bp.post("/logout")
def logout():
    response = jsonify({"ok": True})
    response.delete_cookie(current_app.config["AUTH_COOKIE_NAME"], path="/")
    return response, 200


@auth_bp.get("/me")
def me():
    principal = getattr(g, "principal", None)
    if principal is None:
        return jsonify({"ok": True, "auth_enabled": False, "user": None}), 200
    return jsonify({"ok": True, "auth_enabled": True, "user": principal.to_public()}), 200


@auth_bp.get("/media")
def media_check():
    """Used by the gateway (nginx ``auth_request``) before serving a keyframe image."""
    original = request.headers.get("X-Original-URI") or request.args.get("uri", "")
    if media_decision(original):
        return "", 204
    return "", 403
