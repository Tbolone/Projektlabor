# Backend

FastAPI + SQLAlchemy + PostgreSQL.

## Futtatás

1. Adatbázis indítása (a repo gyökeréből):

   ```bash
   docker compose up -d postgres_db
   ```

2. Adatbázis migrációk futtatása
   uv run alembic upgrade head
   (migráció létrehozása: uv run alembic revision --autogenerate -m "{migration_name}")

3. Backend indítása (a `backend` mappából):

   ```bash
   uv run uvicorn main:app --app-dir src --reload
   ```

   Az API a http://127.0.0.1:8000 címen fut, a Swagger dokumentáció a
   http://127.0.0.1:8000/docs címen érhető el.

## Környezeti változók

| Változó        | Alapérték                                         |
|----------------|---------------------------------------------------|
| `DATABASE_URL` | `postgresql://admin:pass@localhost:5432/database` |
| `SECRET_KEY`   | fejlesztői kulcs – élesben kötelező felülírni     |

Az értékeket a repo gyökerében lévő `.env` fájl tartalmazza, a Docker Compose
onnan olvassa ki őket. Helyi futtatásnál a fenti alapértékek érvényesek.

## Szerkezet

A forrás a `src/` csomag alatt van (`main.py`, `auth_router.py`, `database/`,
`models/`, `repositories/`, `schemas/`, `services/`). A modulok egymást `src.`
előtag nélkül importálják (pl. `from database.db import Base`), ezért a backendet
a `backend` mappából, `--app-dir src` kapcsolóval kell indítani.

## Végpontok

| Metódus | Útvonal              | Leírás                                          |
|---------|----------------------|-------------------------------------------------|
| `GET`   | `/`                  | állapotjelzés                                   |
| `POST`  | `/api/auth/register` | regisztráció (`email`, `name`, `password`)      |
| `POST`  | `/api/auth/login`    | bejelentkezés, JWT tokent ad vissza             |

A regisztráció `201`-et ad sikeres esetben, `409`-et ha az email cím foglalt, és
`422`-t érvénytelen adatra (hibás email, 6 karakternél rövidebb jelszó).
