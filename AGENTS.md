# AGENTS.md

## Estado del repositorio

- Scaffold nuevo: solo existen `main.py` (placeholder de `uv init` que imprime "Hello"), `pyproject.toml`, `uv.lock` y `README.md`.
- La sección **"Arquitectura" del README es el spec a construir, NO el código actual**: `pjecz_can_mayor_flask/`, `cli/` y `seed/` aún no existen. `flask run` fallará hasta crear la app.
- Implementación de referencia: `../pjecz-can-mayor-flask-ANTERIOR` (versión anterior del mismo sistema, Poetry + Python 3.11, paquete `can_mayor/`). Los patrones del README (blueprints con `views.py`/`models.py`/`forms.py`/`templates/`, `UniversalMixin`, HashIDs, permisos 1-4) vienen de ahí. Al portar, verificar contra el `pyproject.toml` nuevo: las dependencias cambiaron (ej. ya no está `rq`).

## Toolchain

- **Python 3.14** (`.python-version`, `requires-python = ">=3.14"`), dependencias con **uv**: `uv sync` instala, `uv add <pkg>` agrega. `uv.lock` está commiteado.

## Lint, formato y tipos

- Config en `pyproject.toml`: black + isort (profile=black) + ruff, todos **line-length 128**; basedpyright modo `basic`, excluye `**/tests`.
- **Ninguna de esas herramientas está en las dependencias** (no hay grupo dev en `pyproject.toml` ni en `uv.lock`): usar `uvx black .`, `uvx ruff check .`, etc., o agregarlas con `uv add --dev`.
- No hay tests ni CI todavía; pytest no está instalado.

## Convenciones

- Dominio y documentación en **español**: modelos en singular (`Usuario`, `Rol`), vistas estándar `datatable_json`, `list_active`, `list_inactive`, `detail`, `new`, `edit`, `delete`, `recover`.
- Templates con extensión **`.jinja2`**, dentro de `templates/<blueprint>/`.
- Eliminado suave: `estatus="A"` activo / `"B"` eliminado; IDs públicos con HashIDs (salt en env `SALT`); contraseñas con passlib `pbkdf2_sha256`.
