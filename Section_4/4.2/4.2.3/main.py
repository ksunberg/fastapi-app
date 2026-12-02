import time

from fastapi import Depends, FastAPI, HTTPException, Request, status

from models import RefreshTokenRequest, UserLogin, UserRegister, user_db
from security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
    verify_token,
)

app = FastAPI(title="JWT + refresh tokens")
refresh_tokens: dict[str, str] = {}
REFRESH_RATE_LIMIT = 5
REFRESH_RATE_WINDOW_SECONDS = 60
_refresh_hits: dict[str, list[float]] = {}


def check_refresh_rate_limit(request: Request) -> None:
    client = request.client.host if request.client else "unknown"
    now = time.monotonic()
    hits = [hit for hit in _refresh_hits.get(client, []) if now - hit < REFRESH_RATE_WINDOW_SECONDS]
    if len(hits) >= REFRESH_RATE_LIMIT:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many requests",
        )
    hits.append(now)
    _refresh_hits[client] = hits


@app.post("/register", status_code=status.HTTP_201_CREATED)
async def register(user: UserRegister):
    if user.username in user_db:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User already exists",
        )

    user_db[user.username] = hash_password(user.password)
    return {"message": "New user created"}


@app.post("/login")
async def login(user: UserLogin):
    if user.username not in user_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    if not verify_password(user.password, user_db[user.username]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authorization failed",
        )
    access_token = create_access_token(user.username)
    refresh_token = create_refresh_token(user.username)
    refresh_tokens[user.username] = refresh_token
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
    }


@app.post("/refresh")
async def refresh(payload: RefreshTokenRequest, request: Request):
    check_refresh_rate_limit(request)
    username = decode_token(payload.refresh_token, expected_type="refresh")
    if not username:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token. Please login again",
        )
    if refresh_tokens.get(username) != payload.refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token not found",
        )
    refresh_tokens.pop(username, None)
    access_token = create_access_token(username)
    new_refresh_token = create_refresh_token(username)
    refresh_tokens[username] = new_refresh_token
    return {
        "access_token": access_token,
        "refresh_token": new_refresh_token,
    }


@app.get("/protected_resource")
async def protected_resource(username: str = Depends(verify_token)):
    return {
        "message": "Access granted",
        "user": username,
    }
