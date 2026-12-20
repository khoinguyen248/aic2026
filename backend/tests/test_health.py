from app import create_app
import json


def test_app_health():
    app = create_app()
    client = app.test_client()

    response = client.get("/health/app")
    body = response.get_json()

    assert response.status_code == 200
    assert body["ok"] is True
    assert body["mongo_enabled"] is False
    assert body["mongo_search_enabled"] is False
    assert body["search_enabled"] is False


def test_mongo_health_when_disabled():
    app = create_app()
    client = app.test_client()

    response = client.get("/health/db1")
    body = response.get_json()

    assert response.status_code == 503
    assert body["enabled"] is False


def test_mongo_search_disabled_by_default():
    # Khi cả hai hệ search tắt thì không có route /search nào.
    app = create_app()
    routes = {rule.rule for rule in app.url_map.iter_rules()}

    assert "/search/asr" not in routes
    assert "/search/ocr" not in routes
    assert "/search/collection" not in routes


def test_mongo_routes_do_not_require_qdrant(monkeypatch):
    monkeypatch.setattr("app.Config.MONGO_SEARCH_ENABLED", True)
    monkeypatch.setattr("app.Config.SEARCH_ENABLED", False)

    app = create_app()
    routes = {rule.rule for rule in app.url_map.iter_rules()}

    # OCR search only needs MongoDB; ASR moved to the search blueprint with the
    # hybrid filters, and semantic seadef test_temporal_frames_uses_video_order(monkeypatch):
    """Neighbouring keyframes are returned in video order around the target frame."""
    from app.controllers import infoframes_controller as ic

    def no_qdrant():
        raise RuntimeError("Qdrant unavailable")

    monkeypatch.setattr(ic, "_get_engine", no_qdrant)
    monkeypatch.setattr(ic, "_scroll_video_from_mongo", lambda video_id: [
        {"idx": 900, "keyframe_order": 2, "frame_id": 90},
        {"idx": 100, "keyframe_order": 0, "frame_id": 10},
        {"idx": 500, "keyframe_order": 1, "frame_id": 50},
        {"idx": 1300, "keyframe_order": 3, "frame_id": 130},
    ])
    app = create_app()

    response = app.test_client().post(
        "/search/infoframes", json={"L": "21", "V": "001", "idx": 500, "window": 1}
    )

    assert response.status_code == 200
    assert [item["idx"] for item in response.get_json()["results"]] == [100, 500, 900]
