# 🇬🇧 Async FastAPI Backend with N+1 Demo, JWT Auth, Tests & Alembic / 🇷🇺 Асинхронный бэкенд на FastAPI с N+1, JWT, Тестами и Alembic

[![CI](https://github.com/Shkvarchenko/async-fastapi-n-plus-1/actions/workflows/ci.yml/badge.svg)](https://github.com/Shkvarchenko/async-fastapi-n-plus-1/actions/workflows/ci.yml)

A robust, fully asynchronous REST API built with **FastAPI**, **SQLAlchemy 2.0**, and **PostgreSQL**. 

This project demonstrates modern backend development best practices, including asynchronous database sessions, secure JWT authentication with refresh token rotation, database migrations with Alembic, Docker containerization with health checks, a **comprehensive integration test suite**, and a practical comparison of the **N+1 query problem** versus the optimal eager loading approach (`selectinload`).

Надежный, полностью асинхронный REST API, построенный с использованием **FastAPI**, **SQLAlchemy 2.0** и **PostgreSQL**.

Этот проект демонстрирует лучшие практики современной бэкенд-разработки: асинхронные сессии баз данных, безопасную JWT-аутентификацию с ротацией refresh-токенов, миграции базы данных через Alembic, контейнеризацию через Docker с проверкой здоровья (healthcheck), **полное покрытие интеграционными тестами**, а также наглядное сравнение **проблемы N+1** с оптимальным подходом жадной загрузки (`selectinload`).

## 🛠 Tech Stack / Стек технологий

*   **Framework:** FastAPI
*   **Database:** PostgreSQL 15
*   **ORM:** SQLAlchemy 2.0 (Async)
*   **Migrations:** Alembic
*   **Security:** JWT (python-jose), Password Hashing (passlib + pbkdf2_sha256)
*   **Testing:** Pytest, pytest-asyncio, httpx
*   **Containerization:** Docker & Docker Compose
*   **Validation:** Pydantic v2
*   **Driver:** asyncpg

## ✨ Key Features / Ключевые особенности

*   **100% Asynchronous:** Uses `AsyncSession` and `async/await` for non-blocking I/O operations.
*   **Comprehensive Test Suite:** 27+ integration tests covering authentication (login, refresh token rotation, reuse detection), full CRUD operations, and negative scenarios (401 Unauthorized, 404 Not Found, 422 Validation Errors) using an isolated test PostgreSQL database.
*   **JWT Authentication:** Secure user registration and login. Passwords are securely hashed. Sensitive routes (like creating products) are protected using OAuth2 password flow.
*   **Database Migrations:** Uses Alembic to safely evolve the database schema without losing existing data.
*   **Clean Architecture:** Separated database configuration, models, schemas, and routers using `APIRouter`. Dependencies are isolated.
*   **Dockerized Environment:** Includes a `docker-compose.yml` with a PostgreSQL `healthcheck` to ensure the web app starts only when the database is fully ready.
*   **N+1 Problem Solution:** Includes specific endpoints (`/products/bad` vs `/products/good`) to demonstrate how to optimize database queries using `selectinload`.
*   **UUIDs as Primary Keys:** Uses UUIDv4 for product IDs to improve scalability and security.

*   **100% Асинхронность:** Используются `AsyncSession` и `async/await` для неблокирующих операций ввода-вывода.
*   **Полное покрытие тестами:** Более 27 интеграционных тестов, покрывающих аутентификацию (логин, ротация refresh-токенов, защита от повторного использования), полный CRUD и негативные сценарии (401, 404, 422) с использованием изолированной тестовой базы PostgreSQL.
*   **JWT Аутентификация:** Безопасная регистрация и вход. Пароли надежно хэшируются. Защищенные роуты (например, создание товара) требуют OAuth2 токен.
*   **Миграции БД:** Используется Alembic для безопасного изменения структуры базы данных без потери существующих данных.
*   **Чистая архитектура:** Конфигурация БД, модели, схемы и роуты разделены. Зависимости (вроде `get_current_user`) вынесены отдельно.
*   **Docker-окружение:** В `docker-compose.yml` настроен `healthcheck` для PostgreSQL, чтобы приложение запускалось после полной готовности базы.
*   **Решение проблемы N+1:** Специальные эндпоинты (`/products/bad` и `/products/good`) демонстрируют оптимизацию запросов с помощью `selectinload`.
*   **UUID первичные ключи:** Для ID товаров используются UUIDv4.

## 🚀 How to Run / Как запустить локально

### Prerequisites / Требования
*   Docker and Docker Compose installed.

### Installation / Установка

1.  Clone the repository / Клонируйте репозиторий:
    ```bash
    git clone https://github.com/Shkvarchenko/async-fastapi-n-plus-1.git
    cd async-fastapi-n-plus-1
    ```

2.  Set up environment variables / Настройте переменные окружения:
    ```bash
    cp .env.example .env
    ```
    *Make sure to set your own `SECRET_KEY` in `.env`! / Обязательно сгенерируйте свой `SECRET_KEY` в `.env`!*

3.  Start the containers / Запустите контейнеры:
    ```bash
    docker compose up -d --build
    ```

4.  Apply database migrations / Примените миграции базы данных:
    ```bash
    docker compose exec web alembic upgrade head
    ```

5.  Access the API / Доступ к API:
    The interactive Swagger UI will be available at / Интерактивная документация Swagger доступна по адресу:
    👉 [http://localhost:8000/docs](http://localhost:8000/docs)

### 🧪 Running Tests / Запуск тестов

This project uses `pytest` with an isolated test database. To run the test suite:

В проекте используется `pytest` с изолированной тестовой базой данных. Чтобы запустить тесты:

1.  Make sure your test database is running (check `conftest.py` for the `TEST_DATABASE_URL`). By default, it uses port `5433`.
    Убедитесь, что ваша тестовая база данных запущена (проверьте `TEST_DATABASE_URL` в `conftest.py`). По умолчанию используется порт `5433`.

2.  Run the tests with verbose output:
    Запустите тесты с подробным выводом:
    ```bash
    pytest -v
    ```

3.  To check code coverage / Чтобы проверить покрытие кода:
    ```bash
    pytest --cov=routers --cov=models
    ```

### Optional: Seed Test Data / Заполнение базы тестовыми данными

To populate the database with products and reviews for testing the N+1 endpoints, run the seed script **inside the web container**:
Чтобы наполнить базу товарами и отзывами для тестирования эндпоинтов N+1, запустите скрипт **внутри контейнера**:

```bash
docker exec -it fastapi-app python seed.py
```

## 📡 API Endpoints / Эндпоинты API

### Authentication / Аутентификация
*   `POST /auth/register` — Register a new user / Зарегистрировать нового пользователя.
*   `POST /auth/login` — Login and receive JWT tokens (access + refresh) / Войти и получить JWT токены (access + refresh).
*   `POST /auth/refresh` — Refresh access token using a valid refresh token / Обновить access-токен с помощью refresh-токена.

### Products CRUD / CRUD для товаров
*   `GET /products/items` — Get a list of all products / Получить список всех товаров.
*   `GET /products/items/{item_id}` — Get a single product by ID / Получить товар по ID.
*   `POST /products/items` 🔒 — Create a new product (Requires Auth) / Создать новый товар (Требуется авторизация).
*   `PATCH /products/items/{item_id}` 🔒 — Partially update a product (Requires Auth) / Частично обновить товар.
*   `PUT /products/items/{item_id}` 🔒 — Fully replace a product (Requires Auth) / Полностью заменить товар.
*   `DELETE /products/items/{item_id}` 🔒 — Delete a product (Requires Auth) / Удалить товар.

### N+1 Query Demonstration / Демонстрация проблемы N+1
*   `GET /products/bad` — Fetches data using the **inefficient way** (1 query + N queries). Check logs using `docker logs fastapi-app`.
*   `GET /products/good` — Fetches data using `selectinload`, resulting in exactly **2 queries** total.

*   `GET /products/bad` — Получает данные **неэффективным способом** (1 запрос + N запросов). Посмотрите логи командой `docker logs fastapi-app`.
*   `GET /products/good` — Получает данные с помощью `selectinload`, что дает ровно **2 запроса** в базу.

## 📁 Project Structure / Структура проекта

```text
.
├── .github/                    # GitHub Actions CI/CD configuration / Конфигурация CI/CD
│   └── workflows/
│       └── ci.yml              # Workflow to run tests / Workflow для запуска тестов
├── alembic.ini                 # Alembic configuration file / Конфигурация Alembic
├── migrations/                 # Database migrations folder / Папка с миграциями
├── tests/                      # Pytest test suite / Набор тестов Pytest
│   ├── conftest.py             # Fixtures: test DB, client, auth, Celery mocks / Фикстуры
│   ├── test_auth.py            # Auth: register, login, refresh rotation / Тесты авторизации
│   ├── test_products.py        # Products CRUD and validation / Тесты CRUD товаров
│   ├── test_redis.py           # Cache hit/miss/invalidation / Тесты Redis-кэша
│   ├── test_celery.py          # Task unit + API triggers .delay() / Тесты Celery
│   └── test_n_plus_one.py      # /bad vs /good: same data + query count / Тесты N+1
├── auth.py                     # JWT creation and password hashing / Логика JWT и паролей
├── celery_app.py               # Celery instance & config (Redis broker/backend) / Настройка Celery
├── tasks.py                    # Background tasks (send_welcome_email) / Фоновые задачи
├── redis_client.py             # Async Redis client for cache (db=0) / Клиент Redis
├── dependencies.py             # Auth dependencies (get_current_user) / Зависимости авторизации
├── database.py                 # Async engine, session, settings, Base / Движок, сессии, Base
├── main.py                     # FastAPI app initialization and router connection / Точка входа
├── models.py                   # SQLAlchemy models (Product, Review, User, RefreshToken)
├── schemas.py                  # Pydantic schemas for validation / Схемы Pydantic
├── routers/                    # API endpoints separated by modules / Эндпоинты по модулям
│   ├── auth.py                 # Auth routes (+ triggers Celery task) / Роуты авторизации
│   └── products.py             # Products CRUD, Redis cache, N+1 demo / Роуты товаров
├── seed.py                     # Script to populate the database / Заполнение БД
├── docker-compose.yml          # Docker services: web, worker, db, db_test, redis
├── Dockerfile                  # Web app & worker container instructions / Dockerfile
├── pytest.ini                  # Pytest configuration / Конфигурация Pytest
├── requirements.txt            # Python dependencies / Зависимости
└── .env.example                # Environment variables template / Шаблон переменных окружения
```

## 📄 License / Лицензия
This project is open-source and available under the MIT License. / Этот проект является открытым и доступен под лицензией MIT.