from datetime import datetime, timezone
from enum import Enum

from pydantic import BaseModel

class Role(str, Enum):
    ADMIN = "admin"
    USER = "user"
    GUEST = "guest"

PERMISSIONS: dict[Role, set[str]] = {
    Role.ADMIN: {"create", "read", "update", "delete"},
    Role.USER: {"read", "update"},
    Role.GUEST: {"read"},
}

class User(BaseModel):
    username: str
    password: str
    role: Role

class UserCreate(BaseModel):
    username: str
    password: str
    role: Role = Role.GUEST

class UserLogin(BaseModel):
    username: str
    password: str

class ResourceCreate(BaseModel):
    title: str
    content: str

class Resource(ResourceCreate):
    id: int
    owner: str
    created_at: datetime
    updated_at: datetime | None = None

users: dict[str, User] = {}
resources: list[Resource] = []
next_id = 1

def init_db() -> None:
    from security import hash_password

    if users:
        return

    users.update(
        {
            "admin": User(
                username="admin",
                password=hash_password("admin123"),
                role=Role.ADMIN,
            ),
            "user": User(
                username="user",
                password=hash_password("user123"),
                role=Role.USER,
            ),
            "guest": User(
                username="guest",
                password=hash_password("guest123"),
                role=Role.GUEST,
            ),
        }
    )

def reset_db() -> None:
    global next_id
    resources.clear()
    next_id = 1

def get_user(username: str) -> User | None:
    return users.get(username)

def add_user(user: User) -> None:
    users[user.username] = user

def create_resource(title: str, content: str, owner: str) -> Resource:
    global next_id
    resource = Resource(
        id=next_id,
        title=title,
        content=content,
        owner=owner,
        created_at=datetime.now(timezone.utc),
    )
    resources.append(resource)
    next_id += 1
    return resource

def list_resources() -> list[Resource]:
    return resources

def get_resource(resource_id: int) -> Resource | None:
    return next(
        (resource for resource in resources if resource.id == resource_id), None
    )

def update_resource(resource_id: int, title: str, content: str) -> Resource | None:
    resource = get_resource(resource_id)
    if resource is None:
        return None

    resource.title = title
    resource.content = content
    resource.updated_at = datetime.now(timezone.utc)
    return resource

def delete_resource(resource_id: int) -> bool:
    resource = get_resource(resource_id)
    if resource is None:
        return False

    resources.remove(resource)
    return True
