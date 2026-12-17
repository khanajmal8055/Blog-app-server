from pwdlib import PasswordHash
import jwt
from datetime import UTC, datetime, timedelta
from fastapi.security import OAuth2PasswordBearer
from app.core.config import get_settings

password_hash = PasswordHash.recommended()

oauth_scheme = OAuth2PasswordBearer(tokenUrl="/api/users/token")


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return password_hash.verify(plain_password, hashed_password)


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    setting = get_settings()

    to_encode = data.copy()

    if expires_delta:
        expire = datetime.now(UTC) + expires_delta
    else:
        expire = datetime.now(UTC) + timedelta(minutes=setting.access_token_expire_minute)

    to_encode.update({"exp": expire})

    encoded_jwt = jwt.encode(
        to_encode,
        setting.secret_key.get_secret_value(),
        algorithm=setting.algorithm
    )

    return encoded_jwt


def verify_jwt(token: str) -> str | None:
    setting = get_settings()
    try:
        payload = jwt.decode(
            token,
            setting.secret_key.get_secret_value(),
            algorithms=[setting.algorithm],
            options={"require": ["exp", "sub"]},

        )
    except jwt.InvalidTokenError:
        return None
    else:
        return payload.get("sub")

