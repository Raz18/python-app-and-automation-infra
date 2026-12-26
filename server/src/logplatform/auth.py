"""Sign-in rules: login sessions, account lockout and who is making a request.

Tokens are random strings, and only their hashes are stored. Each request looks its
session up, so logout, a role change or a deactivation takes effect immediately.
"""

import secrets
from collections.abc import Callable
from datetime import UTC, datetime
from hashlib import sha256
from typing import NamedTuple

from flask import current_app, request
from sqlalchemy import delete, select
from sqlalchemy.orm import Session
from werkzeug.exceptions import Forbidden, TooManyRequests, Unauthorized

from logplatform.config import Settings
from logplatform.db import session_factory
from logplatform.models import LoginSession, Role, User
from logplatform.passwords import verify_password

ACCESS_COOKIE = "access_token"
REFRESH_COOKIE = "refresh_token"


class Tokens(NamedTuple):
    access: str
    refresh: str


def settings() -> Settings:
    value = current_app.config["SETTINGS"]
    assert isinstance(value, Settings)
    return value


def login(username: str, password: str) -> Tokens:
    now = datetime.now(UTC)
    with session_factory()() as db:
        # Locking the row makes parallel guesses count one by one.
        user = db.scalar(select(User).where(User.username == username).with_for_update())
        if user and user.locked_until and user.locked_until > now:
            wait = int((user.locked_until - now).total_seconds()) + 1
            raise TooManyRequests("Too many wrong passwords. Try again later.", retry_after=wait)

        if not verify_password(user.password_hash if user else None, password) or user is None:
            if user:
                _count_failed_login(user, now)
                db.commit()
            raise Unauthorized("Wrong username or password.")
        if not user.is_active:
            raise Forbidden("This user is deactivated.")

        user.failed_logins = 0
        user.locked_until = None
        db.execute(
            delete(LoginSession).where(
                LoginSession.user_id == user.id, LoginSession.refresh_expires_at <= now
            )
        )
        login_session = LoginSession(user_id=user.id)
        tokens = _issue_tokens(login_session, now)
        db.add(login_session)
        db.commit()
        return tokens


def refresh(refresh_token: str) -> Tokens:
    """Replace both tokens; the old ones stop working."""
    now = datetime.now(UTC)
    with session_factory()() as db:
        login_session = db.scalar(
            select(LoginSession)
            .where(
                LoginSession.refresh_token_hash == _hash(refresh_token),
                LoginSession.refresh_expires_at > now,
            )
            .with_for_update(of=LoginSession)
        )
        if login_session is None:
            raise Unauthorized("The refresh token is invalid or has expired.")
        tokens = _issue_tokens(login_session, now)
        db.commit()
        return tokens


def logout() -> None:
    """End the session that either of the request's tokens belongs to."""
    with session_factory()() as db:
        db.execute(
            delete(LoginSession).where(
                (LoginSession.access_token_hash == _hash(_access_token()))
                | (LoginSession.refresh_token_hash == _hash(request.cookies.get(REFRESH_COOKIE)))
            )
        )
        db.commit()


def end_sessions(db: Session, user: User) -> None:
    db.execute(delete(LoginSession).where(LoginSession.user_id == user.id))


def current_user() -> User:
    with session_factory()() as db:
        login_session = db.scalar(
            select(LoginSession).where(
                LoginSession.access_token_hash == _hash(_access_token()),
                LoginSession.access_expires_at > datetime.now(UTC),
            )
        )
        if login_session is None or not login_session.user.is_active:
            raise Unauthorized("Sign in first.")
        return login_session.user


def require_role(role: Role) -> Callable[[], None]:
    """Build a ``before_request`` hook, so the role is checked before the body is read."""

    def check() -> None:
        if current_user().role != role:
            raise Forbidden("Your role does not allow this.")

    return check


def _count_failed_login(user: User, now: datetime) -> None:
    user.failed_logins += 1
    if user.failed_logins >= settings().max_failed_logins:
        user.failed_logins = 0
        user.locked_until = now + settings().lockout_duration


def _issue_tokens(login_session: LoginSession, now: datetime) -> Tokens:
    tokens = Tokens(access=secrets.token_urlsafe(32), refresh=secrets.token_urlsafe(32))
    login_session.access_token_hash = _hash(tokens.access)
    login_session.access_expires_at = now + settings().access_token_lifetime
    login_session.refresh_token_hash = _hash(tokens.refresh)
    login_session.refresh_expires_at = now + settings().refresh_token_lifetime
    return tokens


def _access_token() -> str | None:
    if request.authorization and request.authorization.type == "bearer":
        return request.authorization.token
    return request.cookies.get(ACCESS_COOKIE)


def _hash(token: str | None) -> str:
    return sha256((token or "").encode()).hexdigest()
