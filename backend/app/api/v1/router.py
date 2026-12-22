"""Root router for version 1 of the API."""
from fastapi import APIRouter
from app.api.v1.endpoints import health, location, panchang

api_router = APIRouter()
api_router.include_router(health.router, prefix="/health", tags=["health"])
api_router.include_router(location.router, prefix="/location", tags=["location"])
api_router.include_router(panchang.router, prefix="/panchang", tags=["panchang"])
