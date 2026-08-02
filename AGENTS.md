# AGENTS.md

Sistema web Flask para el Archivo Judicial General. Python 3.14, PostgreSQL, SQLAlchemy, Jinja2. Código y comentarios en español; clases de modelos en singular (`Usuario`, `Rol`).

## Comandos

- Instalar dependencias: `uv sync` (usa `.venv`, gestionado por uv)
- Arrancar en desarrollo: `flask run --port=5000` (requiere `FLASK_APP` de `.env`) o `python3 main.py` (uvicorn con reload)
- CLI (Typer): `python3 cli/app.py db inicializar|alimentar|reiniciar|respaldar` y `python3 cli/app.py usuarios ...`
- Formato: black + isort con `line-length = 128` (ruff igual). No hay CI, pre-commit ni typecheck obligatorio
- Tests: `tests/` está vacío (solo `__init__.py`); pytest está instalado pero no hay suite que mantener

## Entorno (obligatorio antes de ejecutar)

- Copiar `.env.example` a `.env` y completar `SECRET_KEY`, `SALT`, credenciales DB
- El CLI importa paquetes del repo: necesita `PYTHONPATH` apuntando a la raíz (el `.bashrc` del repo lo exporta, junto con `.env`, el venv y los alias `cli` y `arrancar`). Ese `.bashrc` exige estar dentro del toolbox `mnemosine-developer`
- `db inicializar`/`alimentar`/`reiniciar` se niegan a correr si `DEPLOYMENT_ENVIRONMENT` empieza con `PRODUCTION`
- No hay migraciones (sin Alembic/Flask-Migrate): el esquema se crea con `db inicializar` (`drop_all` + `create_all`); cambios de modelo implican reiniciar la BD en desarrollo
- Los CSV de `seed/` exigen `*_id` consecutivos desde 1; `db respaldar` falla si el CSV ya existe (no sobrescribe)

## Arquitectura

- App factory: `pjecz_can_mayor_flask/app.py` (`create_app()`); entrypoint `main.py` apunta a `pjecz_can_mayor_flask.app:create_app()`
- Un directorio por blueprint en `pjecz_can_mayor_flask/blueprints/<nombre>/` con `models.py`, `views.py`, `forms.py` y `templates/<nombre>/*.jinja2` (extensión `.jinja2`, no `.html`)
- Al agregar un blueprint: registrarlo en `app.py`, agregarlo a `seed/modulos.csv` (los permisos se generan por módulo) y correr `db reiniciar`
- Compartido en `pjecz_can_mayor_flask/lib/` (p. ej. `safe_string.py`, `universal_mixin.py`, `datatables.py`); extensiones Flask en `config/extensions.py`; settings pydantic en `config/settings.py`

## Patrones que hay que respetar

- Todo modelo hereda `UniversalMixin`: agrega `creado`, `modificado`, `estatus` y métodos `save()`/`delete()`/`recover()`. Borrado lógico: `estatus="A"` activo, `"B"` eliminado — nunca borrar filas
- IDs públicos con HashIDs (`encode_id`/`decode_id`, salt = `SALT` del `.env`); las URLs internas de DataTable usan el id entero
- Permisos en cada blueprint: `before_request` con `@login_required` + `@permission_required(MODULO, Permiso.VER)`; niveles en `permisos/models.py`: `VER=1, MODIFICAR=2, CREAR=3, ADMINISTRAR=4` (el orden del README es incorrecto, vale el código)
- Vistas estándar por blueprint: `datatable_json`, `list_active`, `list_inactive`, `detail`, `new`, `edit`, `delete`, `recover`; listados server-side vía `lib/datatables.py`
- Contraseñas con passlib `pbkdf2_sha256` (`pwd_context` en `config/extensions.py`)
- Validar strings de entrada con `lib/safe_string.py` (`safe_string`, `safe_clave`, `safe_email`)

## Nota

El skill `.agents/skills/flask-python/SKILL.md` es genérico y menciona Flask-RESTful, Flask-Migrate, JWT y Marshmallow: **nada de eso se usa aquí**. Seguir los patrones de este archivo y del código existente.
