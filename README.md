# Student Manager

REST API системи обліку студентів (Лабораторна робота №10, варіант 1).
Production-oriented версія проєкту: package, configuration через environment
variables, Docker, CI/CD.

## Description

Застосунок зберігає студентів (ім'я, прізвище, група, середній бал) та надає
REST API для пошуку, фільтрації за групою, статистики групи та перенесення
студента між групами.

## Features

- Додавання та перегляд студентів
- Пошук за іменем або прізвищем (без урахування регістру)
- Фільтрація за групою
- Найкращий студент та середній бал групи
- Перенесення студента між групами
- SQLite + SQLAlchemy, FastAPI, Pydantic Settings
- Тести (pytest), lint (ruff), type checking (mypy)
- Docker (multi-stage, non-root, healthcheck), GitHub Actions

## Requirements

Python 3.11+, Docker (для запуску в контейнері).

## Installation

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

## Configuration

Конфігурація передається через environment variables. Для локальної розробки:

```bash
cp .env.example .env
```

| Змінна         | Опис                       | За замовчуванням      |
|----------------|----------------------------|-----------------------|
| `APP_NAME`     | Назва застосунку           | `Student Manager`     |
| `ENVIRONMENT`  | development / production   | `development`         |
| `DATABASE_URL` | Рядок підключення до БД    | `sqlite:///app.db`    |
| `LOG_LEVEL`    | Рівень логування           | `INFO`                |

Файл `.env` у `.gitignore`; реальні secrets у Git, Dockerfile та README
не зберігаються.

## Running locally

```bash
uvicorn student_manager.api:app --reload
# або
student-manager
```

## Running with Docker

```bash
docker build -t student-manager:1.0 .
docker run --rm -p 8000:8000 -e ENVIRONMENT=production -e LOG_LEVEL=INFO \
  student-manager:1.0
```

З persistent volume для SQLite:

```bash
docker run --rm -p 8000:8000 -v student_data:/app/data \
  -e DATABASE_URL=sqlite:////app/data/app.db student-manager:1.0
```

## API

Swagger: <http://localhost:8000/docs>, ReDoc: `/redoc`, схема: `/openapi.json`.

| Метод | Шлях                            | Опис                                   |
|-------|---------------------------------|----------------------------------------|
| GET   | `/health`                       | Health check                           |
| POST  | `/students`                     | Додати студента                        |
| GET   | `/students`                     | Список; `?search=` та `?group_id=`     |
| GET   | `/students/{id}`                | Один студент                           |
| PATCH | `/students/{id}/group`          | Перенести в іншу групу                 |
| GET   | `/groups/{group_id}/students`   | Студенти групи                         |
| GET   | `/groups/{group_id}/statistics` | Кількість, середній бал, найкращий     |

## Testing

```bash
pytest -v
ruff check . && ruff format --check . && mypy src
```

## Packaging

```bash
python -m build        # dist/*.whl та dist/*.tar.gz
```

## Project structure

```
src/student_manager/  api, config, database, models, schemas,
                      repositories, services, logging_config, main
tests/                conftest, test_api, test_repositories, test_config
.github/workflows/    ci.yml
Dockerfile, .dockerignore, .env.example, pyproject.toml
```

## CI/CD

GitHub Actions (`.github/workflows/ci.yml`) при push/PR виконує: ruff check,
ruff format --check, mypy, pytest (coverage ≥ 80%, Python 3.11 і 3.12),
build wheel/sdist (артефакт `dist`), docker build та smoke test `/health`.

## Demo scenario

1. `pytest -v`, `ruff check .`, `mypy src`
2. `python -m build` — показати `dist/`
3. `docker build`, `docker run` — показати `/health` та `/docs`
4. Додати студентів, знайти за прізвищем, переглянути статистику групи,
   перенести студента в іншу групу
5. Показати зелений pipeline у GitHub Actions

## Authors

Цястун Павло Петрович, ФЕП-33с, ЛНУ імені Івана Франка
