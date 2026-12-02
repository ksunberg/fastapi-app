from fastapi import Depends, FastAPI, HTTPException, status

import models
import security

app = FastAPI(
    title="RBAC API",
    description="API с управлением доступом на основе ролей",
    version="1.0.0",
)

models.init_db()

@app.post("/register", status_code=status.HTTP_201_CREATED)
async def register(user: models.UserCreate):
    if models.get_user(user.username):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Пользователь уже существует",
        )
    models.add_user(
        models.User(
            username=user.username,
            password=security.hash_password(user.password),
            role=user.role,
        )
    )
    return {
        "message": "Пользователь создан",
        "username": user.username,
        "role": user.role.value,
    }

@app.post("/login")
async def login(user: models.UserLogin):
    stored = models.get_user(user.username)
    if not stored or not security.verify_password(user.password, stored.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный логин или пароль",
        )
    token = security.create_token(stored.username, stored.role)
    return {
        "access_token": token,
        "token_type": "bearer",
        "role": stored.role.value,
        "username": stored.username,
    }

@app.get("/protected_resource")
async def protected_resource(
    current_user: dict = Depends(security.require_roles([models.Role.ADMIN, models.Role.USER])),):
    return {
        "message": "Access granted",
        "user": current_user["username"],
        "role": current_user["role"].value,
    }

@app.get("/admin-only")
async def admin_only(_: dict = Depends(security.require_roles([models.Role.ADMIN]))):
    return {
        "message": "Административная панель",
        "users": list(models.users.keys()),
        "resources_count": len(models.resources),
    }

@app.post("/resources", status_code=status.HTTP_201_CREATED, response_model=models.Resource,)
async def create_resource(resource: models.ResourceCreate,current_user: dict = Depends(security.require_permission("create")),):
    return models.create_resource(
        title=resource.title,
        content=resource.content,
        owner=current_user["username"],
    )

@app.get("/resources", response_model=list[models.Resource])
async def get_resources(_: dict = Depends(security.require_permission("read"))):
    return models.list_resources()

@app.get("/resources/{resource_id}", response_model=models.Resource)
async def get_resource(resource_id: int, _: dict = Depends(security.require_permission("read")),):
    stored = models.get_resource(resource_id)
    if stored is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ресурс не найден",
        )
    return stored

@app.put("/resources/{resource_id}", response_model=models.Resource)
async def update_resource(resource_id: int, resource: models.ResourceCreate, _: dict = Depends(security.require_permission("update")),):
    stored = models.update_resource(resource_id, resource.title, resource.content)
    if stored is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ресурс не найден",
        )
    return stored

@app.delete("/resources/{resource_id}")
async def delete_resource(resource_id: int, _: dict = Depends(security.require_permission("delete")),):
    if not models.delete_resource(resource_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ресурс не найден",
        )
    return {"message": "Ресурс удален"}
