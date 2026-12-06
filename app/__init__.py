from flask import Flask


def create_app(config=None):
    """Application factory: add config, extensions (db, cache...) here."""
    app = Flask(__name__)
    app.config.from_mapping(SECRET_KEY="change-me")
    if config:
        app.config.update(config)

    from .views import bp as views_bp
    from .api import bp as api_bp

    app.register_blueprint(views_bp)
    app.register_blueprint(api_bp, url_prefix="/api")
    return app
