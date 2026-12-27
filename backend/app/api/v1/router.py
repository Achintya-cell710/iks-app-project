"""Root router for version 1 of the API."""

from fastapi import APIRouter

from app.api.v1.endpoints import health, panchang


api_router = APIRouter()
api_router.include_router(health.router, prefix="/health", tags=["health"])
api_router.include_router(panchang.router, tags=["panchang"])
