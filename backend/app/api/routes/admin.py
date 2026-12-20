from __future__ import annotations

from typing import Any
from uuid import UUID

from fastapi import APIRouter, Response

from app.api.deps import AdminPrincipalDep, ApiKeyControllerDep
from app.schemas.api_keys import CreatedApiKeyResponse
from app.schemas.errors import ErrorResponse

router = APIRouter(prefix="/admin/api-keys", tags=["admin"])

AUTH_ERRORS: dict[int | str, dict[str, Any]] = {
    401: {"model": ErrorResponse, "description": "Clave ausente o inválida"},
    403: {"model": ErrorResponse, "description": "Acceso denegado"},
    404: {
        "model": ErrorResponse,
        "description": "Clave no encontrada en la institución",
    },
    429: {"model": ErrorResponse, "description": "Límite de peticiones superado"},
}


@router.post(
    "",
    summary="Crear clave de API para la institución de la clave actual",
    status_code=201,
    responses=AUTH_ERRORS,
)
async def create_api_key(
    principal: AdminPrincipalDep,
    controller: ApiKeyControllerDep,
) -> CreatedApiKeyResponse:
    return await controller.create(principal.institution_id)


@router.post(
    "/{key_id}/rotate",
    summary="Rotar una clave de la institución",
    responses=AUTH_ERRORS,
)
async def rotate_api_key(
    key_id: UUID,
    principal: AdminPrincipalDep,
    controller: ApiKeyControllerDep,
) -> CreatedApiKeyResponse:
    return await controller.rotate(key_id, principal.institution_id)


@router.post(
    "/{key_id}/revoke",
    summary="Revocar una clave de la institución",
    status_code=204,
    responses=AUTH_ERRORS,
)
async def revoke_api_key(
    key_id: UUID,
    principal: AdminPrincipalDep,
    controller: ApiKeyControllerDep,
) -> Response:
    await controller.revoke(key_id, principal.institution_id)
    return Response(status_code=204)
