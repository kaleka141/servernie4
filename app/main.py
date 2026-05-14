from itertools import count
from threading import Lock

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError

from app.exceptions import CustomExceptionA, CustomExceptionB
from app.schemas import (
    ErrorResponse,
    ProductCreate,
    ProductOut,
    User,
    UserIn,
    UserOut,
)

app = FastAPI(title="КР №4 — FastAPI", version="1.0.0")

# ─────────────────────────────────────────────────────────────────────────────
# In-memory user store (tasks 11.x)
# ─────────────────────────────────────────────────────────────────────────────

_user_db: dict[int, dict] = {}
_id_seq = count(start=1)
_id_lock = Lock()


def _next_user_id() -> int:
    with _id_lock:
        return next(_id_seq)


# ─────────────────────────────────────────────────────────────────────────────
# Exception handlers (tasks 10.1)
# ─────────────────────────────────────────────────────────────────────────────

@app.exception_handler(CustomExceptionA)
async def handle_exception_a(request: Request, exc: CustomExceptionA):
    print(f"[CustomExceptionA] {request.url} — {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            error="CustomExceptionA",
            detail=exc.detail,
            status_code=exc.status_code,
        ).model_dump(),
    )


@app.exception_handler(CustomExceptionB)
async def handle_exception_b(request: Request, exc: CustomExceptionB):
    print(f"[CustomExceptionB] {request.url} — {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            error="CustomExceptionB",
            detail=exc.detail,
            status_code=exc.status_code,
        ).model_dump(),
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = exc.errors()
    print(f"[ValidationError] {request.url} — {errors}")
    return JSONResponse(
        status_code=422,
        content={
            "error": "ValidationError",
            "detail": errors,
            "status_code": 422,
        },
    )


# ─────────────────────────────────────────────────────────────────────────────
# Products endpoints (tasks 10.1 — CustomExceptionA / B demo)
# ─────────────────────────────────────────────────────────────────────────────

_products: dict[int, dict] = {}
_product_seq = count(start=1)


@app.post("/products", response_model=ProductOut, status_code=201,
          tags=["Products"])
def create_product(product: ProductCreate):
    """Creates a product. Raises CustomExceptionA if price <= 0."""
    if product.price <= 0:
        raise CustomExceptionA(f"Price must be positive, got {product.price}")
    pid = next(_product_seq)
    _products[pid] = product.model_dump()
    return {"id": pid, **_products[pid]}


@app.get("/products/{product_id}", response_model=ProductOut, tags=["Products"])
def get_product(product_id: int):
    """Returns a product. Raises CustomExceptionB if not found."""
    if product_id not in _products:
        raise CustomExceptionB(f"Product with id={product_id} not found")
    return {"id": product_id, **_products[product_id]}


# ─────────────────────────────────────────────────────────────────────────────
# User validation endpoint (task 10.2)
# ─────────────────────────────────────────────────────────────────────────────

@app.post("/validate-user", tags=["Validation"])
def validate_user(user: User):
    """Validates user payload via Pydantic; returns echo on success."""
    return {"message": "User is valid", "user": user.model_dump()}


# ─────────────────────────────────────────────────────────────────────────────
# CRUD endpoints for in-memory users (tasks 11.x)
# ─────────────────────────────────────────────────────────────────────────────

from fastapi import HTTPException, Response  # noqa: E402


@app.post("/users", response_model=UserOut, status_code=201, tags=["Users"])
def create_user(user: UserIn):
    user_id = _next_user_id()
    _user_db[user_id] = user.model_dump()
    return {"id": user_id, **_user_db[user_id]}


@app.get("/users/{user_id}", response_model=UserOut, tags=["Users"])
def get_user(user_id: int):
    if user_id not in _user_db:
        raise HTTPException(status_code=404, detail="User not found")
    return {"id": user_id, **_user_db[user_id]}


@app.delete("/users/{user_id}", status_code=204, tags=["Users"])
def delete_user(user_id: int):
    if _user_db.pop(user_id, None) is None:
        raise HTTPException(status_code=404, detail="User not found")
    return Response(status_code=204)
