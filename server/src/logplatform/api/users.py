from flask_openapi3 import APIBlueprint, Tag
from sqlalchemy import select
from sqlalchemy.orm import Session
from werkzeug.exceptions import Conflict, NotFound

from logplatform.auth import current_user, end_sessions, require_role
from logplatform.db import session_factory
from logplatform.models import Role, User
from logplatform.schemas.errors import ErrorResponse
from logplatform.schemas.users import (
    ChangeRoleRequest,
    UserListResponse,
    UserPath,
    UserResponse,
)

blueprint = APIBlueprint(
    "users",
    __name__,
    url_prefix="/api/v1/users",
    abp_tags=[Tag(name="users")],
    abp_security=[{"bearer": []}],
    abp_responses={401: ErrorResponse, 403: ErrorResponse},
)
blueprint.before_request(require_role(Role.ADMIN))


@blueprint.get("", summary="List all Users", responses={200: UserListResponse})
def list_users() -> dict[str, object]:
    with session_factory()() as db:
        users = db.scalars(select(User).order_by(User.username))
        body = UserListResponse(users=[UserResponse.model_validate(user) for user in users])
    return body.model_dump(mode="json")


@blueprint.put(
    "/<int:user_id>/role",
    summary="Change a User's role",
    responses={200: UserResponse, 404: ErrorResponse, 409: ErrorResponse},
)
def change_role(path: UserPath, body: ChangeRoleRequest) -> dict[str, object]:
    with session_factory().begin() as db:
        user = _other_user(db, path.user_id)
        user.role = body.role
    return UserResponse.model_validate(user).model_dump(mode="json")


@blueprint.post(
    "/<int:user_id>/deactivate",
    summary="Deactivate a User and end their sessions",
    responses={200: UserResponse, 404: ErrorResponse, 409: ErrorResponse},
)
def deactivate(path: UserPath) -> dict[str, object]:
    with session_factory().begin() as db:
        user = _other_user(db, path.user_id)
        user.is_active = False
        end_sessions(db, user)
    return UserResponse.model_validate(user).model_dump(mode="json")


def _other_user(db: Session, user_id: int) -> User:
    # Admins cannot change themselves, so the last Admin cannot lock everyone out.
    if user_id == current_user().id:
        raise Conflict("You cannot change your own user.")
    user = db.get(User, user_id)
    if user is None:
        raise NotFound("There is no such user.")
    return user
