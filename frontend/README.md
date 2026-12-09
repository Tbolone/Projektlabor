# Frontend

CustomTkinter asztali alkalmazás, ami a backend API-ját hívja (`http://localhost:8000`).

## Futtatás

A backendnek futnia kell (lásd a gyökérben lévő README-t). A `frontend` mappából:

```bash
uv run python main.py
```

> A `uv run` fontos: ez használja a frontend saját környezetét. Sima
> `python main.py` esetén hiányzó csomagokat (pl. `customtkinter`, `httpx`) fogsz kapni,
> mert azok nem a rendszer-Pythonba vannak telepítve.

## Szerkezet

- `main.py` – az alkalmazás belépési pontja, a nézetek közti váltást kezeli
- `src/views/` – képernyők (login, register, home)
- `src/api/` – a backend hívása (`base_api.py`, `auth_api.py`)
