from __future__ import annotations

from flask import Flask

from app.config import Config
from app.backend_client import BackendClient


def create_app() -> Flask:
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config.from_object(Config)

    # Attach backend client
    app.backend = BackendClient(
        base_url=app.config["BACKEND_BASE_URL"],
        timeout=app.config["BACKEND_TIMEOUT"],
    )

    # Register blueprints
    from app.blueprints.main import bp as main_bp
    from app.blueprints.documents import bp as documents_bp
    from app.blueprints.conversations import bp as conversations_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(documents_bp)
    app.register_blueprint(conversations_bp)

    return app
