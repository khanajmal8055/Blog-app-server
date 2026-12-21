from fastapi import APIRouter, Depends, status, HTTPException, Path
from typing import Annotated
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.security import oauth_scheme, verify_access_token
from app.models.user_model import User
from app.repository.post_repo import PostRepository
from app.repository.user_repo import UserRepository
from app.schemas.auth_schema import Token
from app.schemas.post_schema import PostResponse
from app.service.auth_service import AuthService, EmailAlreadyExistsError, UsernameAlreadyExisted, \
    InvalidCredentialsError
from app.schemas.user_schema import UserCreate, UserPrivate, UserPublic, UserUpdate
from app.db.session import get_db

db_dependency = Annotated[AsyncSession, Depends(get_db)]

router = APIRouter()


async def get_current_user(token: Annotated[str, Depends(oauth_scheme)], db: db_dependency):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    user_id = verify_access_token(token)
    if not user_id:
        raise credentials_exception

    try:
        user_id_int = int(user_id)
    except (TypeError, ValueError):
        raise credentials_exception

    user = await UserRepository(db).get_by_id(user_id_int)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"}
        )

    if not user.is_active:
        raise credentials_exception

    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


@router.post("/register", status_code= status.HTTP_201_CREATED, response_model=UserPrivate)
async def register_new_user(user: UserCreate, db: db_dependency):
    service = AuthService(db)
    try:
        return await service.register(email=user.email, password=user.password, username=user.username)

    except (EmailAlreadyExistsError, UsernameAlreadyExisted) as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc


@router.post("/token", status_code=status.HTTP_200_OK, response_model=Token)
async def login_user(form_data: Annotated[OAuth2PasswordRequestForm, Depends()], db: db_dependency):
    service = AuthService(db)
    try:
        access_token = await service.authenticate_user(form_data.username, form_data.password)

    except InvalidCredentialsError as exc:
        raise HTTPException(status_code=401, detail=str(exc), headers={"WWW-Authenticate": "bearer"}) from exc

    return Token(access_token=access_token, token_type="bearer")


@router.get("/me", status_code=status.HTTP_200_OK, response_model=UserPrivate)
async def read_current_user(current_user: CurrentUser) -> User:
    return current_user


@router.get("/{user_id}", status_code=status.HTTP_200_OK, response_model=UserPublic)
async def get_user_by_id(db: db_dependency, user_id: int = Path(gt=0)) -> User:
    service = UserRepository(db)

    user = await service.get_by_id(user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User Account is inactive")

    return user


@router.get("/post/{user_id}", status_code=status.HTTP_200_OK, response_model=list[PostResponse])
async def get_user_posts(user_id: int , db: db_dependency):
    post_service = PostRepository(db)
    user_service = UserRepository(db)

    user = await user_service.get_by_id(user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    posts = await post_service.get_posts_by_user_id(user_id)

    return posts



@router.put("/update", status_code=status.HTTP_200_OK, response_model=UserPrivate)
async def update_user(user_update: UserUpdate, current_user: CurrentUser, db: db_dependency):
    service = UserRepository(db)
    user = await service.get_by_id(current_user.id)
    if not user:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Not Authorized to update this user')

    if user_update.username is not None:
        existing_user = await service.get_by_username(user_update.username)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already existed"
            )

    if user_update.email is not None:
        existing_user = await service.get_by_email(user_update.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already existed"
            )
    if user_update.email is not None:
        user.email = user_update.email

    if user_update.username is not None:
        user.username = user_update.username

    if user_update.image_file is not None:
        user.image_file = user_update.image_file

    await db.commit()
    await db.refresh(user)
    return user


@router.delete("/delete/me", status_code=status.HTTP_204_NO_CONTENT)
async def delete_me(current_user: Annotated[User, Depends(get_current_user)], db: db_dependency):
    service = UserRepository(db)

    user = await service.get_by_id(current_user.id)

    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='You are not authorized to delete a user')

    await db.delete(user)
    await db.commit()




