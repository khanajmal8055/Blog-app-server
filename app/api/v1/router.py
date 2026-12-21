from fastapi import APIRouter
from app.api.v1.endpoint import health, auth, posts

api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(auth.router, prefix='/api/users', tags=['Users'])
api_router.include_router(posts.router, prefix='/api/posts', tags=['Posts'] )