from pydantic import BaseModel

user_db = {}

class UserRegister(BaseModel):
    username: str
    password: str

class UserLogin(UserRegister):
    pass

class RefreshTokenRequest(BaseModel):
    refresh_token: str
