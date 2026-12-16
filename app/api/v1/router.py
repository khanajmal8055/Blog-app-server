from fastapi import APIRouter
from app.api.v1.endpoint import health

api_router = APIRouter()

api_router.include_router(health.router)