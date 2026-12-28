from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import RedirectResponse

from app.api.routes.admin import router as admin_router
from app.api.routes.auth import router as auth_router
from app.api.routes.health import router as health_router
from app.api.routes.progress import router as progress_router
from app.api.routes.quizzes import router as quizzes_router

api_router = APIRouter()


@api_router.get("/", include_in_schema=False)
async def root() -> RedirectResponse:
    return RedirectResponse(url="/docs", status_code=307)


api_router.include_router(health_router)
api_router.include_router(auth_router)
api_router.include_router(progress_router)
api_router.include_router(quizzes_router)
api_router.include_router(admin_router)
