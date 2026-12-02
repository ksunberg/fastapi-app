import time
from fastapi import FastAPI, HTTPException, Request, status, Depends
from models import users_db, UserRegister, UserLogin
from security import hash_password, verify_password, verify_token, create_access_token

app = FastAPI()

_LIMITS = {"/register": 1, "/login": 5}
_hits: dict[tuple[str, str], list[float]] = {}


def rate_limit(request: Request):
    key = (request.url.path, request.client.host if request.client else "unknown")
    now = time.monotonic()
    hits = [t for t in _hits.get(key, []) if now - t < 60]
    if len(hits) >= _LIMITS.get(request.url.path, 10**9):
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS, "Too many requests")
    _hits[key] = hits + [now]


@app.post("/register", status_code=status.HTTP_201_CREATED)#, dependencies=[Depends(rate_limit)])
async def register(user: UserRegister, request: Request):
    rate_limit(request)
    if user.username in users_db:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User already exists"
        )
    hashed_password = hash_password(user.password)
    users_db[user.username] = hashed_password
    return {"message": "New user created"}


@app.post("/login", dependencies=[Depends(rate_limit)])
async def login(user: UserLogin):
    if user.username not in users_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    stored_hash = users_db[user.username]
    if not verify_password(user.password, stored_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authorization failed"
        )
    access_token = create_access_token(user.username)
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


@app.get("/protected_resource")
async def protected_resource(username: str = Depends(verify_token)):
    return {
        "message": "Access granted",
        "user": username
    }
