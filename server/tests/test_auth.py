"""Time-dependent rules, which the black-box suite cannot test without waiting."""

from datetime import timedelta

from flask.testing import FlaskClient
from werkzeug.test import TestResponse

from logplatform import create_app
from logplatform.config import Settings

CREDENTIALS = {"username": "dana", "password": "correct-password"}


def login_after_lockout(client: FlaskClient, settings: Settings) -> TestResponse:
    client.post("/api/v1/auth/register", json=CREDENTIALS)
    for _ in range(settings.max_failed_logins):
        client.post("/api/v1/auth/login", json=CREDENTIALS | {"password": "wrong"})
    return client.post("/api/v1/auth/login", json=CREDENTIALS)


def test_lockout_says_when_to_retry(client: FlaskClient, settings: Settings) -> None:
    response = login_after_lockout(client, settings)

    assert response.status_code == 429
    assert 0 < int(response.headers["Retry-After"]) <= 60


def test_lockout_ends_after_the_configured_time(client: FlaskClient, settings: Settings) -> None:
    settings.lockout_duration = timedelta(0)

    assert login_after_lockout(client, settings).status_code == 200


def test_expired_tokens_are_rejected(settings: Settings) -> None:
    settings.access_token_lifetime = timedelta(0)
    settings.refresh_token_lifetime = timedelta(0)
    client = create_app(settings).test_client(use_cookies=False)
    client.post("/api/v1/auth/register", json=CREDENTIALS)
    tokens = client.post("/api/v1/auth/login", json=CREDENTIALS).get_json()

    me = client.get(
        "/api/v1/auth/me", headers={"Authorization": f"Bearer {tokens['access_token']}"}
    )
    refresh = client.post("/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]})

    assert me.status_code == 401
    assert refresh.status_code == 401
