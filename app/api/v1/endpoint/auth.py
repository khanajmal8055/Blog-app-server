from fastapi import APIRouter, Depends, status, HTTPException
from typing import Annotated

from sqlalchemy.ext.asyncio import AsyncSession
from app.service.auth_service import AuthService, EmailAlreadyExistsError, UsernameAlreadyExisted
from app.schemas.user_schema import UserCreate, UserPrivate
from app.db.session import get_db

db_dependency = Annotated[AsyncSession, Depends(get_db)]

router = APIRouter()


@router.post("/register", status_code= status.HTTP_201_CREATED, response_model=UserPrivate)
async def register_new_user(user: UserCreate, db: db_dependency):
    service = AuthService(db)
    try:
        return await service.register(email=user.email, password=user.password, username=user.username)

    except (EmailAlreadyExistsError, UsernameAlreadyExisted) as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc






