from datetime import timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.security import hash_password, verify_password, create_access_token
from app.models.user_model import User
from app.repository.user_repo import UserRepository


class EmailAlreadyExistsError(Exception):
    """Raised when registering with an email that is already in use."""


class UsernameAlreadyExisted(Exception):
    """Raised when registering with an username that is already in use."""


class InvalidCredentialsError(Exception):
    """Raised when login credentials are invalid or the account is inactive."""


class AuthService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.users = UserRepository(session)

    async def register(self, email: str, username: str, password: str) -> User:
        existing_email = await self.users.get_by_email(email)
        existing_username = await self.users.get_by_username(username)
        if existing_email is not None :
            raise EmailAlreadyExistsError("A user with this email is already existed")

        if existing_username is not None:
            raise UsernameAlreadyExisted("A user with this username is already existed")

        password_hash = hash_password(password)
        user = await self.users.create(email, username, password_hash)
        await self.session.commit()
        return user

    async def authenticate_user(self, username: str, password: str) -> str:
        setting = get_settings()

        user = await self.users.get_by_username(username)

        if user is None or not verify_password(password, user.password_hash):
            raise InvalidCredentialsError("Invalid username or password")

        if not user.is_active:
            raise InvalidCredentialsError("User account is inactive")

        access_token_expires = timedelta(minutes=setting.access_token_expire_minutes)

        return create_access_token(data={"sub": str(user.id)}, expires_delta=access_token_expires)






