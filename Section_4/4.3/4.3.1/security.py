from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from passlib.context import CryptContext

from models import PERMISSIONS, Role

SECRET_KEY = "your-secret-key-here-2024-change-me-in-production"
ALGORITHM = "HS256"
TOKEN_EXPIRE_MINUTES = 30

security = HTTPBearer()
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_token(username: str, role: Role) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": username,
        "role": role.value,
        "iat": now,
        "exp": now + timedelta(minutes=TOKEN_EXPIRE_MINUTES),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security),) -> dict:
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Токен истек")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Невалидный токен")
    try:
        return {"username": payload["sub"], "role": Role(payload["role"])}
    except (KeyError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Некорректные данные токена",
        )

def require_roles(allowed_roles: list[Role]):
    def check(current_user: dict = Depends(get_current_user)) -> dict:
        if current_user["role"] not in allowed_roles:
            roles = ", ".join(role.value for role in allowed_roles)
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail=f"Доступ запрещен. Требуется роль: {roles}",)
        return current_user
    return check

def require_permission(permission: str):
    def check(current_user: dict = Depends(get_current_user)) -> dict:
        if permission not in PERMISSIONS[current_user["role"]]:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail=f"Доступ запрещен. Требуется разрешение: {permission}")
        return current_user
    return check
