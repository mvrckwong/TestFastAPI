from fastapi import APIRouter

from app.api.v1.api import api_router as api_router_v1
from app.core.config import settings

api_router = APIRouter()
api_router.include_router(api_router_v1, prefix=settings.API_VERSION_V1_STR)
