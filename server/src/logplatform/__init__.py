"""Security log management platform: the API server."""

from flask import Response
from flask_openapi3 import Info, OpenAPI
from werkzeug.exceptions import HTTPException

from logplatform.api import auth, health, users
from logplatform.config import Settings
from logplatform.db import init_db
from logplatform.schemas.errors import ErrorResponse


def create_app(settings: Settings | None = None) -> OpenAPI:
    """Application factory.

    Building the app inside a function, rather than at import time, means
    tests and the production server can each create one with their own
    settings.
    """
    settings = settings or Settings()

    app = OpenAPI(
        __name__,
        info=Info(title="Security Log Management API", version="1"),
        security_schemes={"bearer": {"type": "http", "scheme": "bearer"}},
    )
    app.config["SETTINGS"] = settings

    init_db(app, settings.database_url)
    app.register_error_handler(HTTPException, _error_response)
    for blueprint in (health.blueprint, auth.blueprint, users.blueprint):
        app.register_api(blueprint)

    return app


def _error_response(error: HTTPException) -> Response:
    """Answer every error as JSON, keeping its headers such as Retry-After."""
    body = ErrorResponse(message=error.description or error.name)
    headers = [header for header in error.get_headers() if header[0] != "Content-Type"]
    return Response(body.model_dump_json(), error.code, headers, content_type="application/json")
