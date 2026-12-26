from flask import Response, jsonify, request
from flask_openapi3 import APIBlueprint, Tag
from sqlalchemy.exc import IntegrityError
from werkzeug.exceptions import Conflict

from logplatform import auth
from logplatform.db import session_factory
from logplatform.models import Role, User
from logplatform.passwords import hash_password
from logplatform.schemas.auth import LoginRequest, RefreshRequest, TokenResponse
from logplatform.schemas.errors import ErrorResponse
from logplatform.schemas.users import NewCredentials, UserResponse

PREFIX = "/api/v1/auth"
blueprint = APIBlueprint("auth", __name__, url_prefix=PREFIX, abp_tags=[Tag(name="auth")])


@blueprint.post(
    "/register",
    summary="Register a new User, who starts as a Viewer",
    responses={201: UserResponse, 409: ErrorResponse},
)
def register(body: NewCredentials) -> tuple[dict[str, object], int]:
    user = User(
        username=body.username, password_hash=hash_password(body.password), role=Role.VIEWER
    )
    try:
        with session_factory().begin() as db:
            db.add(user)
    except IntegrityError:
        raise Conflict("This username is taken.") from None
    return UserResponse.model_validate(user).model_dump(mode="json"), 201


@blueprint.post(
    "/login",
    summary="Sign in",
    responses={200: TokenResponse, 401: ErrorResponse, 403: ErrorResponse, 429: ErrorResponse},
)
def login(body: LoginRequest) -> Response:
    return _token_response(auth.login(body.username, body.password))


@blueprint.post(
    "/refresh",
    summary="Exchange a refresh token for new tokens",
    responses={200: TokenResponse, 401: ErrorResponse},
)
def refresh(body: RefreshRequest) -> Response:
    token = body.refresh_token or request.cookies.get(auth.REFRESH_COOKIE, "")
    return _token_response(auth.refresh(token))


@blueprint.post("/logout", summary="Sign out", responses={204: None})
def logout() -> Response:
    auth.logout()
    response = Response(status=204)
    response.delete_cookie(auth.ACCESS_COOKIE, path="/api")
    response.delete_cookie(auth.REFRESH_COOKIE, path=PREFIX)
    return response


@blueprint.get(
    "/me",
    summary="Show the signed-in User",
    responses={200: UserResponse, 401: ErrorResponse},
    security=[{"bearer": []}],
)
def me() -> dict[str, object]:
    return UserResponse.model_validate(auth.current_user()).model_dump(mode="json")


def _token_response(tokens: auth.Tokens) -> Response:
    settings = auth.settings()
    body = TokenResponse(
        access_token=tokens.access,
        refresh_token=tokens.refresh,
        expires_in=int(settings.access_token_lifetime.total_seconds()),
    )
    response = jsonify(body.model_dump())
    for name, value, lifetime, path in (
        (auth.ACCESS_COOKIE, tokens.access, settings.access_token_lifetime, "/api"),
        (auth.REFRESH_COOKIE, tokens.refresh, settings.refresh_token_lifetime, PREFIX),
    ):
        # SameSite=Strict stops other sites from making signed-in requests (CSRF).
        response.set_cookie(
            name,
            value,
            max_age=lifetime,
            path=path,
            secure=settings.cookie_secure,
            httponly=True,
            samesite="Strict",
        )
    return response
