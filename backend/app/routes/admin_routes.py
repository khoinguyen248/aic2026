"""Administration of users, roles, departments, and department grants (UC-14)."""
from flask import Blueprint, current_app, g, jsonify, request
from pymongo.errors import DuplicateKeyError

from ..auth import store
from ..auth.policy import ROLE_LABELS, ROLE_PERMISSIONS
from ..auth.security import hash_password

admin_bp = Blueprint("admin", __name__)


def _actor() -> str:
    principal = getattr(g, "principal", None)
    return principal.username if principal else "system"


def _bad(message: str, status: int = 400, code: str = "invalid_input"):
    return jsonify({"ok": False, "error": message, "code": code}), status


@admin_bp.get("/roles")
def roles():
    return jsonify({"ok": True, "roles": [
        {"id": r, "label": ROLE_LABELS[r], "permissions": sorted(p)} for r, p in ROLE_PERMISSIONS.items()
    ]}), 200


@admin_bp.get("/users")
def users():
    return jsonify({"ok": True, "users": store.list_users(store.get_db())}), 200


@admin_bp.post("/users")
def create_user():
    data = request.get_json(silent=True) or {}
    db = store.get_db()
    try:
        username = store.validate_username(data.get("username"))
        role = store.validate_role(data.get("role", "department_user"))
        password_hash = hash_password(str(data.get("password") or ""))
        departments = list(data.get("departments") or [])
        for dep in departments:
            if not store.department_exists(db, store.validate_department_id(dep)):
                raise ValueError(f"unknown department: {dep}")
    except ValueError as exc:
        return _bad(str(exc))
    try:
        db[store.USERS].insert_one({
            "username": username,
            "display_name": str(data.get("display_name") or username).strip()[:80],
            "password_hash": password_hash,
            "role": role,
            "status": store.ACTIVE,
            "created_at": store.now(),
            "created_by": _actor(),
        })
    except DuplicateKeyError:
        return _bad("This username already exists.", 409, "duplicate")
    store.set_grants(db, username, departments, _actor())
    current_app.logger.info("User %s created by %s", username, _actor())
    return jsonify({"ok": True, "user": store.public_user(db, store.find_user(db, username))}), 201


@admin_bp.patch("/users/<username>")
def update_user(username):
    data = request.get_json(silent=True) or {}
    db = store.get_db()
    user = store.find_user(db, username)
    if user is None:
        return _bad("User not found.", 404, "not_found")

    changes = {}
    try:
        if "display_name" in data:
            changes["display_name"] = str(data["display_name"] or user["username"]).strip()[:80]
        if "role" in data:
            changes["role"] = store.validate_role(data["role"])
        if "status" in data:
            if data["status"] not in (store.ACTIVE, store.DISABLED):
                raise ValueError("status must be 'active' or 'disabled'")
            changes["status"] = data["status"]
        if data.get("password"):
            changes["password_hash"] = hash_password(str(data["password"]))
        departments = data.get("departments")
        if departments is not None:
            for dep in departments:
                if not store.department_exists(db, store.validate_department_id(dep)):
                    raise ValueError(f"unknown department: {dep}")
    except ValueError as exc:
        return _bad(str(exc))

    removing_admin = user.get("role") == "administrator" and (
        changes.get("role", "administrator") != "administrator" or changes.get("status") == store.DISABLED
    )
    if removing_admin and user["username"] == _actor():
        return _bad("You cannot remove your own administrator access.", 409, "self_lockout")
    if removing_admin and store.count_active_admins(db) <= 1:
        return _bad("At least one active administrator is required.", 409, "last_admin")

    if changes:
        changes["updated_at"] = store.now()
        changes["updated_by"] = _actor()
        db[store.USERS].update_one({"_id": user["_id"]}, {"$set": changes})
    if departments is not None:
        store.set_grants(db, user["username"], list(departments), _actor())
    current_app.logger.info("User %s updated by %s: %s", user["username"], _actor(), sorted(changes))
    return jsonify({"ok": True, "user": store.public_user(db, store.find_user(db, user["username"]))}), 200


@admin_bp.get("/departments")
def departments():
    return jsonify({"ok": True, "departments": store.list_departments(store.get_db())}), 200


@admin_bp.post("/departments")
def create_department():
    data = request.get_json(silent=True) or {}
    db = store.get_db()
    try:
        dep_id = store.validate_department_id(data.get("id"))
    except ValueError as exc:
        return _bad(str(exc))
    name = str(data.get("name") or "").strip()
    if not name:
        return _bad("Department name is required.")
    try:
        db[store.DEPARTMENTS].insert_one({
            "_id": dep_id, "name": name[:80],
            "description": str(data.get("description") or "")[:300],
            "created_at": store.now(), "created_by": _actor(),
        })
    except DuplicateKeyError:
        return _bad("This department already exists.", 409, "duplicate")
    return jsonify({"ok": True, "department": {"id": dep_id, "name": name}}), 201
