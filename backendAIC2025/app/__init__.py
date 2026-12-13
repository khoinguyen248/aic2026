from flask import Flask, jsonify
from flask_cors import CORS

from .config import Config
from .extensions import mongo, mongo2


def create_app(overrides: dict | None = None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if overrides:
        app.config.update(overrides)

    CORS(
        app,
        resources={r"/*": {"origins": "*"}},
        supports_credentials=True,
    )

    if Config.MONGO_ENABLED:
        if not Config.MONGO_URI or not Config.MONGO_URI2:
            raise RuntimeError(
                "MONGO_ENABLED=true nhưng MONGO_URI hoặc MONGO_URI2 chưa được cấu hình"
            )

        mongo.init_app(app)
        mongo2.init_app(app, uri=Config.MONGO_URI2)

    @app.get("/health/app")
    def health_app():
        return jsonify(
            {
                "ok": True,
                "environment": Config.APP_ENV,
                "mongo_enabled": Config.MONGO_ENABLED,
                "mongo_search_enabled": Config.MONGO_SEARCH_ENABLED,
                "search_enabled": Config.SEARCH_ENABLED,
            }
        ), 200

    @app.get("/health/db1")
    def health_db1():
        if not Config.MONGO_ENABLED:
            return jsonify(
                {
                    "ok": False,
                    "enabled": False,
                    "message": "MongoDB is disabled",
                }
            ), 503

        try:
            mongo.db.command("ping")
            return jsonify({"ok": True, "db": "MONGO_URI"}), 200
        except Exception as exc:
            return jsonify({"ok": False, "error": str(exc)}), 500

    @app.get("/health/db2")
    def health_db2():
        if not Config.MONGO_ENABLED:
            return jsonify(
                {
                    "ok": False,
                    "enabled": False,
                    "message": "MongoDB is disabled",
                }
            ), 503

        try:
            mongo2.db.command("ping")
            return jsonify({"ok": True, "db": "MONGO_URI2"}), 200
        except Exception as exc:
            return jsonify({"ok": False, "error": str(exc)}), 500

    # Authentication, administration, and collection management (department scope).
    from .auth.middleware import init_auth

    init_auth(app)
    if app.config.get("AUTH_ENABLED"):
        from .routes.admin_routes import admin_bp
        from .routes.auth_routes import auth_bp
        from .routes.collection_routes import admin_collections_bp, collections_bp

        app.register_blueprint(auth_bp, url_prefix="/auth")
        app.register_blueprint(admin_bp, url_prefix="/admin")
        app.register_blueprint(collections_bp, url_prefix="/collections")
        app.register_blueprint(admin_collections_bp, url_prefix="/admin/collections")
    else:
        # The gateway always asks before serving a keyframe; without auth, allow it.
        app.add_url_rule("/auth/media", "media_open", lambda: ("", 204), methods=["GET"])
        app.add_url_rule(
            "/auth/me", "me_open",
            lambda: jsonify({"ok": True, "auth_enabled": False, "user": None}),
            methods=["GET"],
        )

    # OCR/ASR chỉ cần MongoDB; không phụ thuộc vào Qdrant hay model visual.
    if Config.MONGO_SEARCH_ENABLED:
        from .routes.mongo_search_routes import mongo_search_bp

        app.register_blueprint(mongo_search_bp, url_prefix="/search")

    # Lấy ±N keyframe chỉ đọc metadata, không phụ thuộc Qdrant/FAISS/model.
    from .routes.temporal_routes import temporal_bp

    app.register_blueprint(temporal_bp, url_prefix="/search")

    if Config.SEARCH_ENABLED:
        from .routes.qdrant_routes import qdrant_bp
        app.register_blueprint(qdrant_bp, url_prefix="/search")

        try:
            from .routes.search_routes import search_bp
            app.register_blueprint(search_bp, url_prefix="/search")
        except Exception as exc:
            app.logger.warning("Không load được search_bp (TRAKE/ASR/OCR): %s", exc)
    else:
        # Dù SEARCH_ENABLED=false, vẫn đăng ký /framerange và /infoframes
        # vì chúng chỉ cần Qdrant (không cần BEiT-3/FAISS model).
        try:
            from .controllers.infoframes_controller import frames_in_range, temporal_frames
            from flask import Blueprint
            _info_bp = Blueprint("infoframes_fallback", __name__)
            _info_bp.add_url_rule("/infoframes", view_func=temporal_frames, methods=["POST"])
            _info_bp.add_url_rule("/framerange", view_func=frames_in_range, methods=["POST"])
            app.register_blueprint(_info_bp, url_prefix="/search")
        except Exception as exc:
            app.logger.warning("/search/framerange fallback disabled: %s", exc)


    return app
