# КР №4 — FastAPI: Alembic, обработка ошибок, тесты

**Дисциплина:** Технологии разработки серверных приложений  
**Студент:** Клименко Ю.А., ЭФБО 09-24  

---

## Содержание

| Задание | Что реализовано |
|---------|-----------------|
| 9.1 | Alembic-миграции: создание таблицы `products`, добавление поля `description` |
| 10.1 | Кастомные исключения `CustomExceptionA` / `CustomExceptionB` + обработчики |
| 10.2 | Валидация пользователя через Pydantic (`/validate-user`) |
| 11.1 | Синхронные тесты с `TestClient` (pytest) |
| 11.2 | Асинхронные тесты с `httpx.AsyncClient` + `ASGITransport` + `Faker` |

---

## Установка и запуск

```bash
# 1. Клонировать и перейти в папку
git clone <repo-url> && cd kr4

# 2. Установить зависимости
pip install -r requirements.txt

# 3. Применить миграции (создаёт products.db)
alembic upgrade head

# 4. Добавить тестовые записи в таблицу (задание 9.1, п.5)
python seed_db.py

# 5. Запустить приложение
uvicorn app.main:app --reload
```

Документация API после запуска: http://127.0.0.1:8000/docs

---

## Проверка функциональности

### Задание 9.1 — миграции

```bash
# Просмотр истории миграций
alembic history

# Откат и повторное применение
alembic downgrade -1
alembic upgrade head
```

### Задание 10.1 — кастомные исключения

```bash
# CustomExceptionA (отрицательная цена → 422)
curl -X POST http://localhost:8000/products \
  -H "Content-Type: application/json" \
  -d '{"title":"bad","price":-1,"count":1,"description":"test"}'

# CustomExceptionB (не найдено → 404)
curl http://localhost:8000/products/9999
```

### Задание 10.2 — валидация

```bash
# Корректный пользователь → 200
curl -X POST http://localhost:8000/validate-user \
  -H "Content-Type: application/json" \
  -d '{"username":"yura","age":20,"email":"y@example.com","password":"pass1234"}'

# Невалидные данные (возраст ≤ 18) → 422
curl -X POST http://localhost:8000/validate-user \
  -H "Content-Type: application/json" \
  -d '{"username":"baby","age":15,"email":"a@b.com","password":"pass1234"}'
```

---

## Запуск тестов

```bash
# Все тесты (22 кейса)
pytest -v

# Только синхронные (задание 11.1)
pytest tests/test_sync.py -v

# Только асинхронные (задание 11.2)
pytest tests/test_async.py -v
```

Ожидаемый результат: **22 passed**.

---

## Структура проекта

```
kr4/
├── app/
│   ├── main.py          # FastAPI-приложение
│   ├── models.py        # SQLAlchemy-модель Product
│   ├── schemas.py       # Pydantic-схемы
│   ├── exceptions.py    # CustomExceptionA / B
│   └── database.py      # Движок SQLite + сессия
├── alembic_migrations/
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
│       ├── 0001_create_products.py
│       └── 0002_add_description.py
├── tests/
│   ├── test_sync.py     # Задание 11.1 (TestClient)
│   └── test_async.py    # Задание 11.2 (AsyncClient + Faker)
├── seed_db.py
├── alembic.ini
├── pytest.ini
├── requirements.txt
└── README.md
```
