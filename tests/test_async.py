"""
Задание 11.2 — асинхронные тесты с pytest-asyncio + httpx.AsyncClient + Faker.
Покрывает: /users (POST, GET, DELETE) со всеми edge-кейсами.
"""
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from faker import Faker

from app.main import app, _user_db

fake = Faker("ru_RU")


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture(autouse=True)
def isolate_db():
    """Чистое состояние in-memory хранилища для каждого теста."""
    _user_db.clear()
    yield
    _user_db.clear()


@pytest_asyncio.fixture
async def async_client():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        yield client


@pytest.fixture
def user_payload():
    """Валидные данные пользователя через Faker."""
    return {
        "username": fake.user_name(),
        "age": fake.random_int(min=18, max=80),
    }


# ── Tests ─────────────────────────────────────────────────────────────────────

class TestUsersAsync:
    @pytest.mark.asyncio
    async def test_create_user_returns_201(self, async_client, user_payload):
        resp = await async_client.post("/users", json=user_payload)
        assert resp.status_code == 201
        body = resp.json()
        assert body["username"] == user_payload["username"]
        assert body["age"] == user_payload["age"]
        assert isinstance(body["id"], int)

    @pytest.mark.asyncio
    async def test_create_user_response_structure(self, async_client, user_payload):
        resp = await async_client.post("/users", json=user_payload)
        body = resp.json()
        assert set(body.keys()) == {"id", "username", "age"}

    @pytest.mark.asyncio
    async def test_get_existing_user_returns_200(self, async_client, user_payload):
        create_resp = await async_client.post("/users", json=user_payload)
        uid = create_resp.json()["id"]

        resp = await async_client.get(f"/users/{uid}")
        assert resp.status_code == 200
        assert resp.json()["id"] == uid
        assert resp.json()["username"] == user_payload["username"]

    @pytest.mark.asyncio
    async def test_get_nonexistent_user_returns_404(self, async_client):
        resp = await async_client.get("/users/99999")
        assert resp.status_code == 404
        assert resp.json()["detail"] == "User not found"

    @pytest.mark.asyncio
    async def test_delete_existing_user_returns_204(self, async_client, user_payload):
        create_resp = await async_client.post("/users", json=user_payload)
        uid = create_resp.json()["id"]

        resp = await async_client.delete(f"/users/{uid}")
        assert resp.status_code == 204

    @pytest.mark.asyncio
    async def test_get_deleted_user_returns_404(self, async_client, user_payload):
        create_resp = await async_client.post("/users", json=user_payload)
        uid = create_resp.json()["id"]
        await async_client.delete(f"/users/{uid}")

        resp = await async_client.get(f"/users/{uid}")
        assert resp.status_code == 404

    @pytest.mark.asyncio
    async def test_double_delete_returns_404(self, async_client, user_payload):
        create_resp = await async_client.post("/users", json=user_payload)
        uid = create_resp.json()["id"]

        await async_client.delete(f"/users/{uid}")
        resp = await async_client.delete(f"/users/{uid}")
        assert resp.status_code == 404

    @pytest.mark.asyncio
    async def test_multiple_users_isolated(self, async_client):
        """Несколько пользователей не смешиваются, IDs уникальны."""
        users = [
            {"username": fake.user_name(), "age": fake.random_int(18, 60)}
            for _ in range(3)
        ]
        created = []
        for u in users:
            r = await async_client.post("/users", json=u)
            created.append(r.json())

        ids = [u["id"] for u in created]
        assert len(set(ids)) == 3  # все IDs уникальны

    @pytest.mark.asyncio
    async def test_delete_nonexistent_returns_404(self, async_client):
        resp = await async_client.delete("/users/88888")
        assert resp.status_code == 404

    @pytest.mark.asyncio
    async def test_create_user_boundary_age(self, async_client):
        """Граничный возраст (0, отрицательный) — проверяем, что принимается
        (модель UserIn не валидирует age, в отличие от User из задания 10.2)."""
        resp = await async_client.post("/users", json={"username": "edge", "age": 0})
        assert resp.status_code == 201
