from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from app.api.deps import get_health_controller
from app.controllers.health import HealthController
from app.schemas.health import HealthResponse

router = APIRouter(tags=["health"])


@router.get(
    "/health",
    summary="Estado del servicio y la base de datos",
    responses={
        200: {"model": HealthResponse, "description": "Servicio operativo"},
        503: {"model": HealthResponse, "description": "Base de datos no disponible"},
    },
)
async def health_check(
    controller: Annotated[HealthController, Depends(get_health_controller)],
) -> JSONResponse:
    return await controller.get_health()
