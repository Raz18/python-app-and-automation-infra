"""Security log management platform: the API server."""

from flask_openapi3 import Info, OpenAPI

from logplatform.api import health
from logplatform.config import Settings
from logplatform.db import init_db


def create_app(settings: Settings | None = None) -> OpenAPI:
    """Application factory.

    Building the app inside a function, rather than at import time, means
    tests and the production server can each create one with their own
    settings.
    """
    settings = settings or Settings()

    app = OpenAPI(__name__, info=Info(title="Security Log Management API", version="1"))
    app.config["SETTINGS"] = settings

    init_db(app, settings.database_url)
    app.register_api(health.blueprint)

    return app
