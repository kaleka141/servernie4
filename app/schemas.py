from pydantic import BaseModel, conint
from typing import Optional
from pydantic import EmailStr, constr


# ── Products ──────────────────────────────────────────────────────────────────

class ProductBase(BaseModel):
    title: str
    price: float
    count: int
    description: str


class ProductCreate(ProductBase):
    pass


class ProductOut(ProductBase):
    id: int

    model_config = {"from_attributes": True}


# ── Users (задание 10.2 / 11.x) ──────────────────────────────────────────────

class User(BaseModel):
    username: str
    age: conint(gt=18)
    email: EmailStr
    password: constr(min_length=8, max_length=16)
    phone: Optional[str] = "Unknown"


class UserIn(BaseModel):
    username: str
    age: int


class UserOut(BaseModel):
    id: int
    username: str
    age: int


# ── Error responses ───────────────────────────────────────────────────────────

class ErrorResponse(BaseModel):
    error: str
    detail: str
    status_code: int
