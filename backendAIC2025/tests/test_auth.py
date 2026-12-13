"""Authentication, RBAC, and department-scope tests (in-memory MongoDB)."""
import json

import mongomock
import pytest
from flask import jsonify, request

from app import create_app
from app.auth import store
from app.auth.security import hash_password
from app.services import collection_service as cs

SECRET = "test-secret-key-for-unit-tests-only"
PASSWORD = "correct horse battery"


@pytest.fixture()
def db():
    database = mongomock.MongoClient()["test"]
    store.ensure_indexes(database)
    for dep in ("news", "sports", "documentary"):
        database[store.DEPARTMENTS].insert_one({"_id": dep, "name": dep.title()})
    collections = {
        "L21": ("news", ["L21_V001", "L21_V002"]),
        "L23": ("sports", ["L23_V001"]),
        "L27": ("documentary", ["L27_V001"]),
    }
    for col_id, (dep, videos) in collections.items():
        database[store.COLLECTIONS].insert_one({
            "_id": col_id, "department_id": dep, "state": store.PUBLISHED,
            "video_ids": videos, "modes": ["visual", "ocr"], "models": ["beit3"],
        })
    users = [
        ("admin", "administrator", []),
        ("archive.manager", "archive_manager", ["news", "sports"]),
        ("news.editor", "department_user", ["news"]),
        ("all.editor", "department_user", ["news", "sports", "documentary"]),
        ("gone.editor", "department_user", ["news"]),
    ]
    for username, role, deps in users:
        database[store.USERS].insert_one({
            "username": username, "role": role, "password_hash": hash_password(PASSWORD),
            "status": store.DISABLED if username.startswith("gone") else store.ACTIVE,
        })
        store.set_grants(database, username, deps, "test")
    return database


@pytest.fixture()
def app(db):
    application = create_app({
        "AUTH_ENABLED": True,
        "JWT_SECRET": SECRET,
        "AUTH_DB_FACTORY": lambda: db,
        "TESTING": True,
    })

    def fake_search():
        return jsonify({"ok": True, "count": 3, "results": [
            {"video_id": "L21_V001", "frame_id": 10},
            {"video_id": "L23_V001", "frame_id": 20},
            {"video_id": "L27_V001", "frame_id": 30},
        ]})

    def fake_detail():
        data = request.get_json(silent=True) or {}
        return jsonify({"ok": True, "video_id": data.get("video_id")})

    application.add_url_rule("/search/fake", view_func=fake_search, methods=["POST"])
    application.add_url_rule("/search/frame_detail_fake", view_func=fake_detail, methods=["POST"])
    return application


@pytest.fixture()
def client(app):
    return app.test_client()


def login(client, username, password=PASSWORD):
    return client.post("/auth/login", json={"username": username, "password": password})


def auth_header(client, username):
    token = login(client, username).get_json()["token"]
    return {"Authorization": f"Bearer {token}"}


# --------------------------------------------------------------- authentication

def test_login_success_returns_token_scope_and_cookie(client):
    response = login(client, "news.editor")
    body = response.get_json()
    assert response.status_code == 200
    assert body["token"]
    assert body["user"]["collections"] == ["L21"]
    assert "vr_token=" in response.headers.get("Set-Cookie", "")


@pytest.mark.parametrize("username,password", [("news.editor", "wrong password"), ("nobody", PASSWORD),
                                               ("gone.editor", PASSWORD)])
def test_login_failures_share_one_generic_message(client, username, password):
    response = login(client, username, password)
    assert response.status_code == 401
    assert response.get_json()["error"] == "Invalid username or password."


def test_protected_endpoint_requires_token(client):
    assert client.post("/search/fake").status_code == 401


def test_invalid_token_is_rejected(client):
    response = client.post("/search/fake", headers={"Authorization": "Bearer not-a-token"})
    assert response.status_code == 401


def test_disabled_account_loses_access_on_next_request(client, db):
    headers = auth_header(client, "news.editor")
    db[store.USERS].update_one({"username": "news.editor"}, {"$set": {"status": store.DISABLED}})
    assert client.post("/search/fake", headers=headers).status_code == 401


def test_health_is_public(client):
    assert client.get("/health/app").status_code == 200


# --------------------------------------------------------------- department scope

def test_search_results_are_filtered_to_user_departments(client):
    response = client.post("/search/fake", headers=auth_header(client, "news.editor"))
    body = response.get_json()
    assert [r["video_id"] for r in body["results"]] == ["L21_V001"]
    assert body["count"] == 1
    assert response.headers["X-Scope-Filtered"] == "2"


def test_user_with_all_departments_is_unfiltered(client):
    body = client.post("/search/fake", headers=auth_header(client, "all.editor")).get_json()
    assert len(body["results"]) == 3


def test_revoked_grant_applies_on_next_request(client, db):
    headers = auth_header(client, "news.editor")
    db[store.GRANTS].delete_many({"username": "news.editor"})
    body = client.post("/search/fake", headers=headers).get_json()
    assert body["results"] == []


def test_direct_request_for_out_of_scope_video_is_denied(client):
    headers = auth_header(client, "news.editor")
    allowed = client.post("/search/frame_detail_fake", json={"video_id": "L21_V002"}, headers=headers)
    denied = client.post("/search/frame_detail_fake", json={"video_id": "L23_V001"}, headers=headers)
    by_lv = client.post("/search/frame_detail_fake", json={"L": "23", "V": "001"}, headers=headers)
    assert allowed.status_code == 200
    assert denied.status_code == 403 and denied.get_json()["code"] == "out_of_scope"
    assert by_lv.status_code == 403


def test_administrator_without_grant_sees_no_footage(client):
    body = client.post("/search/fake", headers=auth_header(client, "admin")).get_json()
    assert body["results"] == []


def test_withdrawn_collection_leaves_scope(client, db):
    headers = auth_header(client, "all.editor")
    db[store.COLLECTIONS].update_one({"_id": "L27"}, {"$set": {"state": cs.READY}})
    body = client.post("/search/fake", headers=headers).get_json()
    assert {r["video_id"] for r in body["results"]} == {"L21_V001", "L23_V001"}


# --------------------------------------------------------------- media gateway check

@pytest.mark.parametrize("uri,status", [
    ("/frames/Keyframes/L21_V001/000020.webp", 204),
    ("/frames/L21_V001/000020.webp", 204),
    ("/frames/Keyframes/L23_V001/000020.webp", 403),
    ("/frames/unknown.webp", 403),
])
def test_media_check_uses_cookie_and_scope(client, uri, status):
    login(client, "news.editor")  # sets the session cookie on the test client
    response = client.get("/auth/media", headers={"X-Original-URI": uri})
    assert response.status_code == status


def test_media_check_without_session_is_unauthenticated(client):
    response = client.get("/auth/media", headers={"X-Original-URI": "/frames/L21_V001/000020.webp"})
    assert response.status_code == 401


# --------------------------------------------------------------- administration

def test_department_user_cannot_manage_users(client):
    response = client.get("/admin/users", headers=auth_header(client, "news.editor"))
    assert response.status_code == 403


def test_admin_creates_user_with_grants(client, db):
    headers = auth_header(client, "admin")
    response = client.post("/admin/users", headers=headers, json={
        "username": "sports.editor", "password": "a-long-password", "role": "department_user",
        "departments": ["sports"],
    })
    assert response.status_code == 201
    assert response.get_json()["user"]["departments"] == ["sports"]
    stored = db[store.USERS].find_one({"username": "sports.editor"})
    assert stored["password_hash"].startswith("$2")  # bcrypt, never plain text


@pytest.mark.parametrize("payload,status", [
    ({"username": "x", "password": "a-long-password"}, 400),
    ({"username": "valid.name", "password": "short"}, 400),
    ({"username": "valid.name", "password": "a-long-password", "role": "superuser"}, 400),
    ({"username": "valid.name", "password": "a-long-password", "departments": ["finance"]}, 400),
    ({"username": "news.editor", "password": "a-long-password"}, 409),
])
def test_admin_user_validation(client, payload, status):
    assert client.post("/admin/users", headers=auth_header(client, "admin"), json=payload).status_code == status


def test_admin_cannot_remove_own_admin_role(client):
    response = client.patch("/admin/users/admin", headers=auth_header(client, "admin"), json={"role": "department_user"})
    assert response.status_code == 409


def test_archive_manager_reads_departments_but_cannot_create(client):
    headers = auth_header(client, "archive.manager")
    assert client.get("/admin/departments", headers=headers).status_code == 200
    assert client.post("/admin/departments", headers=headers, json={"id": "x1", "name": "X"}).status_code == 403


def test_collections_endpoint_lists_only_permitted(client):
    body = client.get("/collections", headers=auth_header(client, "news.editor")).get_json()
    assert [c["id"] for c in body["collections"]] == ["L21"]


# --------------------------------------------------------------- collection management

def test_department_user_cannot_publish(client):
    response = client.post("/admin/collections/L27/publish", headers=auth_header(client, "news.editor"),
                           json={"department_id": "news"})
    assert response.status_code == 403


def test_archive_manager_needs_grant_for_target_department(client):
    response = client.post("/admin/collections/L27/publish", headers=auth_header(client, "archive.manager"),
                           json={"department_id": "documentary"})
    assert response.status_code == 403


def _write_package(root, ocr_rows, asr_rows=None):
    pkg = root / "pkg"
    (pkg / "ocr").mkdir(parents=True)
    (pkg / "ocr" / "L29_V001.json").write_text(json.dumps(ocr_rows), encoding="utf-8")
    if asr_rows is not None:
        (pkg / "asr").mkdir()
        (pkg / "asr" / "L29_V001.json").write_text(json.dumps(asr_rows), encoding="utf-8")
    return pkg


def _kf(frame, stamp, text=""):
    return {"video_id": "L29_V001", "frame_id": frame, "frame_stamp": stamp, "ocr_text": text,
            "path": f"Keyframes/L29_V001/{frame:06d}.webp"}


def test_import_valid_package_then_publish(client, db, app, tmp_path):
    _write_package(tmp_path, [_kf(0, 0.0, "MEKONG"), _kf(25, 1.0)],
                   [{"id": 1, "video_id": "L29_V001", "t_start": 0.0, "t_end": 2.0, "frame_start": 0, "frame_end": 50,
                     "text": "dòng sông"}])
    app.config["PACKAGE_ROOT"] = str(tmp_path)
    app.config["KEYFRAMES_PATH"] = None
    db[store.GRANTS].insert_one({"username": "archive.manager", "department_id": "documentary"})
    headers = auth_header(client, "archive.manager")

    response = client.post("/admin/collections/import", headers=headers, json={"collection_id": "L29", "package": "pkg"})
    report = response.get_json()["report"]
    assert response.status_code == 200, report
    assert report["state"] == cs.READY and report["keyframes"] == 2
    assert set(report["modes"]) >= {"visual", "ocr", "asr", "ordered_events"}
    assert db["ocr_metadata"].count_documents({"collection_id": "L29"}) == 2

    published = client.post("/admin/collections/L29/publish", headers=headers, json={"department_id": "documentary"})
    assert published.status_code == 200
    assert published.get_json()["collection"]["state"] == store.PUBLISHED


def test_import_invalid_package_fails_without_touching_data(client, db, app, tmp_path):
    db["ocr_metadata"].insert_one({"video_id": "L29_V001", "frame_id": 0, "frame_stamp": 0.0, "marker": "old"})
    _write_package(tmp_path, [_kf(0, 0.0), _kf(0, 1.0), _kf(50, 0.5), {"video_id": "L30_V001", "frame_id": 1,
                                                                     "frame_stamp": 0.1}],
                   [{"id": 9, "video_id": "L29_V001", "t_start": 3.0, "t_end": 2.0}])
    app.config["PACKAGE_ROOT"] = str(tmp_path)
    app.config["KEYFRAMES_PATH"] = None
    response = client.post("/admin/collections/import", headers=auth_header(client, "archive.manager"),
                           json={"collection_id": "L29", "package": "pkg"})
    body = response.get_json()
    assert response.status_code == 422
    errors = " | ".join(body["report"]["errors"])
    assert "duplicate keyframe" in errors
    assert "timestamp decreases" in errors
    assert "does not belong to collection" in errors
    assert "t_start must be smaller" in errors
    assert db["ocr_metadata"].find_one({"video_id": "L29_V001"})["marker"] == "old"
    assert db[store.COLLECTIONS].find_one({"_id": "L29"})["state"] == cs.FAILED


def test_package_path_traversal_is_rejected(client, app, tmp_path):
    app.config["PACKAGE_ROOT"] = str(tmp_path)
    response = client.post("/admin/collections/import", headers=auth_header(client, "archive.manager"),
                           json={"collection_id": "L29", "package": "../../etc"})
    assert response.status_code == 400


# --------------------------------------------------------------- vector pre-filter

def test_qdrant_scope_condition_lists_permitted_videos(app, db):
    pytest.importorskip("qdrant_client")
    from flask import g

    from app.auth.scope import qdrant_scope_condition

    with app.test_request_context("/search/collection"):
        g.principal = store.build_principal(db, store.find_user(db, "news.editor"))
        g.scope_unrestricted = False
        condition = qdrant_scope_condition()
        assert condition.key == "video_id"
        assert sorted(condition.match.any) == ["L21_V001", "L21_V002"]
        g.scope_unrestricted = True
        assert qdrant_scope_condition() is None


def test_auth_disabled_keeps_previous_behaviour():
    app = create_app({"AUTH_ENABLED": False})
    routes = {rule.rule for rule in app.url_map.iter_rules()}
    assert "/auth/login" not in routes
    assert app.test_client().get("/health/app").status_code == 200
