"""Entry point for the production WSGI server: ``gunicorn logplatform.wsgi:app``."""

from logplatform import create_app

app = create_app()
