"""
Задание 11.1 — модульные тесты с TestClient (синхронные).
Покрывает: кастомные исключения (10.1) и валидацию Pydantic (10.2).
"""
import pytest
from fastapi.testclient import TestClient

from app.main import app, _products, _user_db

client = TestClient(app, raise_server_exceptions=False)


@pytest.fixture(autouse=True)
def clear_stores():
    """Очистка in-memory хранилищ перед каждым тестом."""
    _products.clear()
    _user_db.clear()
    yield
    _products.clear()
    _user_db.clear()


# ── CustomExceptionA / B (задание 10.1) ──────────────────────────────────────

class TestCustomExceptions:
    def test_create_product_success(self):
        resp = client.post("/products", json={
            "title": "Monitor", "price": 299.99, "count": 10,
            "description": "4K display"
        })
        assert resp.status_code == 201
        data = resp.json()
        assert data["title"] == "Monitor"
        assert data["id"] is not None

    def test_create_product_negative_price_raises_exception_a(self):
        resp = client.post("/products", json={
            "title": "Bad item", "price": -5.0, "count": 1,
            "description": "negative price"
        })
        assert resp.status_code == 422
        body = resp.json()
        assert body["error"] == "CustomExceptionA"
        assert "positive" in body["detail"]

    def test_get_product_not_found_raises_exception_b(self):
        resp = client.get("/products/9999")
        assert resp.status_code == 404
        body = resp.json()
        assert body["error"] == "CustomExceptionB"
        assert "9999" in body["detail"]

    def test_get_product_success(self):
        create = client.post("/products", json={
            "title": "Keyboard", "price": 59.99, "count": 20,
            "description": "Mechanical"
        })
        pid = create.json()["id"]
        resp = client.get(f"/products/{pid}")
        assert resp.status_code == 200
        assert resp.json()["title"] == "Keyboard"

    def test_error_response_model_fields(self):
        """ErrorResponse содержит все обязательные поля."""
        resp = client.get("/products/1234")
        body = resp.json()
        assert "error" in body
        assert "detail" in body
        assert "status_code" in body


# ── Validation endpoint (задание 10.2) ───────────────────────────────────────

class TestUserValidation:
    VALID_USER = {
        "username": "yura",
        "age": 20,
        "email": "yura@example.com",
        "password": "secret123",
    }

    def test_valid_user_returns_200(self):
        resp = client.post("/validate-user", json=self.VALID_USER)
        assert resp.status_code == 200
        assert resp.json()["message"] == "User is valid"

    def test_age_too_young_returns_422(self):
        data = {**self.VALID_USER, "age": 17}
        resp = client.post("/validate-user", json=data)
        assert resp.status_code == 422

    def test_invalid_email_returns_422(self):
        data = {**self.VALID_USER, "email": "not-an-email"}
        resp = client.post("/validate-user", json=data)
        assert resp.status_code == 422

    def test_password_too_short_returns_422(self):
        data = {**self.VALID_USER, "password": "short"}
        resp = client.post("/validate-user", json=data)
        assert resp.status_code == 422

    def test_password_too_long_returns_422(self):
        data = {**self.VALID_USER, "password": "a" * 17}
        resp = client.post("/validate-user", json=data)
        assert resp.status_code == 422

    def test_optional_phone_default(self):
        resp = client.post("/validate-user", json=self.VALID_USER)
        assert resp.json()["user"]["phone"] == "Unknown"

    def test_optional_phone_custom(self):
        data = {**self.VALID_USER, "phone": "+79991234567"}
        resp = client.post("/validate-user", json=data)
        assert resp.json()["user"]["phone"] == "+79991234567"
