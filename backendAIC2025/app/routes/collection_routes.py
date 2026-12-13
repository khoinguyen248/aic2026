"""Collections visible to the user, and collection management for archive managers."""
from flask import Blueprint, current_app, g, jsonify, request

from ..auth import store
from ..services import collection_service as cs

collections_bp = Blueprint("collections", __name__)
admin_collections_bp = Blueprint("admin_collections", __name__)


def _actor() -> str:
    principal = getattr(g, "principal", None)
    return principal.username if principal else "system"


@collections_bp.get("")
def my_collections():
    """Published collections in the user's departments, with their available modes."""
    db = store.get_db()
    principal = getattr(g, "principal", None)
    query = {"state": store.PUBLISHED}
    if principal is not None:
        query["_id"] = {"$in": sorted(principal.collections)}
    departments = {d["id"]: d["name"] for d in store.list_departments(db)}
    rows = []
    for col in db[store.COLLECTIONS].find(query).sort("_id", 1):
        row = cs.public_collection(col)
        row["department_name"] = departments.get(row["department_id"], row["department_id"])
        row.pop("errors", None)
        rows.append(row)
    return jsonify({"ok": True, "collections": rows}), 200


@admin_collections_bp.get("")
def all_collections():
    db = store.get_db()
    rows = [cs.public_collection(c) for c in db[store.COLLECTIONS].find({}).sort("_id", 1)]
    return jsonify({"ok": True, "collections": rows}), 200


def _check_department_grant(department_id: str):
    principal = getattr(g, "principal", None)
    if principal is not None and department_id not in principal.departments:
        return jsonify({"ok": False, "error": "You hold no grant for this department.", "code": "forbidden"}), 403
    return None


@admin_collections_bp.post("/import")
def import_collection():
    data = request.get_json(silent=True) or {}
    collection_id = str(data.get("collection_id") or "").strip().upper()
    package = str(data.get("package") or "").strip()
    if not collection_id or not package:
        return jsonify({"ok": False, "error": "collection_id and package are required", "code": "invalid_input"}), 400
    db = store.get_db()
    try:
        package_dir = cs.resolve_package(current_app.config["PACKAGE_ROOT"], package)
        report = cs.import_package(db, collection_id, package_dir,
                                   current_app.config.get("KEYFRAMES_PATH"), _actor())
    except cs.PackageError as exc:
        return jsonify({"ok": False, "error": str(exc), "code": "invalid_package"}), 400
    status = 200 if report["state"] != cs.FAILED else 422
    return jsonify({"ok": report["state"] != cs.FAILED, "report": report}), status


@admin_collections_bp.post("/<collection_id>/publish")
def publish_collection(collection_id):
    data = request.get_json(silent=True) or {}
    department_id = str(data.get("department_id") or "").strip().lower()
    denied = _check_department_grant(department_id)
    if denied:
        return denied
    try:
        col = cs.publish(store.get_db(), collection_id.upper(), department_id, _actor())
    except cs.PackageError as exc:
        return jsonify({"ok": False, "error": str(exc), "code": "invalid_state"}), 409
    return jsonify({"ok": True, "collection": col}), 200


@admin_collections_bp.post("/<collection_id>/withdraw")
def withdraw_collection(collection_id):
    db = store.get_db()
    col = db[store.COLLECTIONS].find_one({"_id": collection_id.upper()})
    if col is not None:
        denied = _check_department_grant(col.get("department_id"))
        if denied:
            return denied
    try:
        result = cs.withdraw(db, collection_id.upper(), _actor())
    except cs.PackageError as exc:
        return jsonify({"ok": False, "error": str(exc), "code": "invalid_state"}), 409
    return jsonify({"ok": True, "collection": result}), 200
