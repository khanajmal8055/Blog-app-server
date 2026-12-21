from typing import Annotated

from fastapi import APIRouter, status, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.repository.post_repo import PostRepository
from app.schemas.post_schema import PostResponse

router = APIRouter()

db_dependency = Annotated[AsyncSession, Depends(get_db)]


@router.get("", status_code=status.HTTP_200_OK,  response_model=list[PostResponse])
async def get_posts(db: db_dependency):
    service = PostRepository(db)

    posts = await service.get_all_posts()

    return posts
