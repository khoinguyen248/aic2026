"""MongoDB persistence for users, roles, departments, grants, and collections."""
from __future__ import annotations

import datetime as dt
import re

from flask import current_app

from .policy import ROLE_LABELS, ROLE_PERMISSIONS, Principal

USERS = "users"
DEPARTMENTS = "departments"
GRANTS = "grants"
COLLECTIONS = "collections"

ACTIVE = "active"
DISABLED = "disabled"
PUBLISHED = "published"

_USERNAME = re.compile(r"^[a-z0-9][a-z0-9._-]{2,31}$")
_DEPARTMENT_ID = re.compile(r"^[a-z][a-z0-9_-]{1,31}$")


def now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def get_db():
    """Database holding the access-policy collections.

    Tests inject a factory through ``app.config['AUTH_DB_FACTORY']``.
    """
    factory = current_app.config.get("AUTH_DB_FACTORY")
    if factory is not None:
        return factory()
    from ..services.mongo_search import get_database

    return get_database()


def ensure_indexes(db) -> None:
    db[USERS].create_index("username", unique=True)
    db[GRANTS].create_index([("username", 1), ("department_id", 1)], unique=True)
    db[COLLECTIONS].create_index("department_id")


# --------------------------------------------------------------------------- users

def validate_username(username: str) -> str:
    username = (username or "").strip().lower()
    if not _USERNAME.match(username):
        raise ValueError("username must be 3-32 characters: a-z, 0-9, '.', '_' or '-'")
    return username


def validate_role(role: str) -> str:
    if role not in ROLE_PERMISSIONS:
        raise ValueError(f"unknown role: {role}")
    return role


def find_user(db, username: str) -> dict | None:
    return db[USERS].find_one({"username": (username or "").strip().lower()})


def public_user(db, user: dict) -> dict:
    return {
        "username": user["username"],
        "display_name": user.get("display_name") or user["username"],
        "role": user.get("role"),
        "role_label": ROLE_LABELS.get(user.get("role"), user.get("role")),
        "status": user.get("status", ACTIVE),
        "departments": sorted(grants_of(db, user["username"])),
        "created_at": _iso(user.get("created_at")),
        "last_login_at": _iso(user.get("last_login_at")),
    }


def list_users(db) -> list[dict]:
    return [public_user(db, u) for u in db[USERS].find({}, {"password_hash": 0}).sort("username", 1)]


def count_active_admins(db) -> int:
    return db[USERS].count_documents({"role": "administrator", "status": ACTIVE})


# --------------------------------------------------------------------------- departments

def validate_department_id(department_id: str) -> str:
    department_id = (department_id or "").strip().lower()
    if not _DEPARTMENT_ID.match(department_id):
        raise ValueError("department id must be 2-32 characters: a-z, 0-9, '_' or '-'")
    return department_id


def list_departments(db) -> list[dict]:
    rows = []
    for dep in db[DEPARTMENTS].find({}).sort("_id", 1):
        rows.append({
            "id": dep["_id"],
            "name": dep.get("name", dep["_id"]),
            "description": dep.get("description", ""),
            "collections": sorted(c["_id"] for c in db[COLLECTIONS].find({"department_id": dep["_id"]}, {"_id": 1})),
        })
    return rows


def department_exists(db, department_id: str) -> bool:
    return db[DEPARTMENTS].count_documents({"_id": department_id}, limit=1) > 0


# --------------------------------------------------------------------------- grants

def grants_of(db, username: str) -> set[str]:
    return {g["department_id"] for g in db[GRANTS].find({"username": username}, {"department_id": 1})}


def set_grants(db, username: str, departments: list[str], actor: str) -> None:
    wanted = {validate_department_id(d) for d in departments}
    unknown = sorted(d for d in wanted if not department_exists(db, d))
    if unknown:
        raise ValueError(f"unknown department(s): {', '.join(unknown)}")
    current = grants_of(db, username)
    for dep in current - wanted:
        db[GRANTS].delete_one({"username": username, "department_id": dep})
    for dep in wanted - current:
        db[GRANTS].insert_one({
            "username": username,
            "department_id": dep,
            "granted_by": actor,
            "granted_at": now(),
        })


# --------------------------------------------------------------------------- collections

def published_collections(db, departments: set[str]) -> list[dict]:
    if not departments:
        return []
    return list(db[COLLECTIONS].find({"department_id": {"$in": sorted(departments)}, "state": PUBLISHED}))


def build_principal(db, user: dict) -> Principal:
    departments = grants_of(db, user["username"])
    cols = published_collections(db, departments)
    video_ids: set[str] = set()
    for col in cols:
        video_ids.update(col.get("video_ids", []))
    return Principal(
        username=user["username"],
        role=user.get("role", ""),
        display_name=user.get("display_name", ""),
        departments=frozenset(departments),
        collections=frozenset(c["_id"] for c in cols),
        video_ids=frozenset(video_ids),
    )


def all_collection_ids(db) -> set[str]:
    """Every registered collection, whatever its state.

    Scope filtering may be skipped only when a user can see *all* of these: data of a
    withdrawn or not-yet-published collection still exists in the stores.
    """
    return {c["_id"] for c in db[COLLECTIONS].find({}, {"_id": 1})}


def _iso(value):
    if isinstance(value, dt.datetime):
        return value.isoformat()
    return value
