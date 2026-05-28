from fastapi import APIRouter

api_router = APIRouter()

from .auth import router as auth_router
from .apis import router as apis_router
from .monitoring import router as monitoring_router
from .analytics import router as analytics_router
from .notifications import router as notifications_router

api_router.include_router(auth_router, prefix="/auth", tags=["auth"])
api_router.include_router(apis_router, prefix="/apis", tags=["apis"])
api_router.include_router(monitoring_router, prefix="/monitoring", tags=["monitoring"])
api_router.include_router(analytics_router, prefix="/analytics", tags=["analytics"])
api_router.include_router(notifications_router, prefix="/notifications", tags=["notifications"])

