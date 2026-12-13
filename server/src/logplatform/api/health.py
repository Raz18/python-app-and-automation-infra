from importlib.metadata import version

from flask_openapi3 import APIBlueprint, Tag

from logplatform.db import database_is_reachable
from logplatform.schemas.health import DependencyStatus, HealthResponse, ServiceStatus

blueprint = APIBlueprint("health", __name__, url_prefix="/api/v1", abp_tags=[Tag(name="health")])


@blueprint.get(
    "/health",
    summary="Report whether the service and its database are usable",
    responses={200: HealthResponse, 503: HealthResponse},
)
def get_health() -> tuple[dict[str, object], int]:
    database_up = database_is_reachable()
    body = HealthResponse(
        status=ServiceStatus.OK if database_up else ServiceStatus.DEGRADED,
        database=DependencyStatus.UP if database_up else DependencyStatus.DOWN,
        version=version("logplatform"),
    )
    # 503 lets load balancers and Compose health checks act on the status code
    # alone, without parsing the body.
    return body.model_dump(mode="json"), 200 if database_up else 503
