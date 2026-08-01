# pjecz-can-mayor-flask

Sistema web para administrar archivos usado por el Archivo Judicial General.

## Tecnologías utilizadas

- Python 3.14
- Flask
- SQLAlchemy
- PostgreSQL
- Bootstrap 5
- Jinja2

## Puesta en producción puede ser de dos maneras

- Contenedores Docker/Podman que usan Nginx con proxy reverso y Gunicorn para servir la aplicación Flask
- Google Cloud Run

## Arquitectura

- **Entry**: `main.py` donde uvicorn carga `pjecz_can_mayor_flask.app:app`
- **App factory**: `pjecz_can_mayor_flask/app.py` crea Flask app, registra blueprints e inicia extensions
- **Blueprints**: en `pjecz_can_mayor_flask/blueprints/`: cada uno tiene `views.py`, `models.py`, `forms.py`, `templates/`
- **Models**: en `pjecz_can_mayor_flask/blueprints/models.py`: modelos ORM de la base de datos (SQLAlchemy) cada uno contiene una clase con nombre en sigular en español (por ejemplo `Usuario`, `Rol`)
- **Views**: en `pjecz_can_mayor_flask/blueprints/views.py`: vistas (Flask views) para procesar las peticiones HTTP, las funciones comunes son `datatable_json`, `list_active`, `list_inactive`, `detail`, `new`, `edit`, `delete` y `recover`
- **Forms**: en `pjecz_can_mayor_flask/blueprints/forms.py`: clases con formualrios (Flask-WTF) donde se valida la información enviada por el usuario
- **Templates**: en `pjecz_can_mayor_flask/blueprints/templates/`: archivos HTML (Jinja2) que se renderizan en las vistas, dentro de `templates/` hay otro subdirectorio con el mismo nombre del blueprint (por ejemplo `templates/usuarios/`), las plantillas comunes son `list.html` (usada por las vistas `datatable_json`, `list_active`, `list_inactive`), `detail.html`, `new.html` y `edit.html`
- **Libraries**: en `pjecz_can_mayor_flask/lib/`: funciones comunes a todos los blueprints y CLI, por ejemplo `pjecz_can_mayor_flask/lib/safe_string.py` contiene funciones para manejar validar strings, otro ejemplo es `pjecz_can_mayor_flask/lib/universal_mixin.py` que contiene la clase `UniversalMixin` que es usada por todos los modelos para agregar campos comunes
- **Configuration**: en `pjecz_can_mayor_flask/config/` se encuentra `settings.py` (pydantic-settings) y `extensions.py` (Flask extensions)
- **Seed data**: en `seed/` se encuentran los archivos de datos iniciales para la base de datos, por ejemplo `seed/modulos.csv` contiene los módulos iniciales
- **Command Line Interface (CLI)**: en `cli/app.py` se encuentra una aplicación de línea de comandos hecha con Typer que sirve para inicializar la base de datos, cambiar las contraseñas de los usuarios y más.

## Patrones clave

- Todos los modelos heredan `UniversalMixin` con el cual se agregan las propiedades `creado`, `modificado`, `estatus` y los métodos `save()`/`delete()`
- Eliminado suave: `estatus="A"` activo, `estatus="B"` eliminado
- IDs expuestos via HashIDs (salt en la variable de entorno `SALT`)
- Contraseñas se guardan cifradas en la base de datos con passlib `pbkdf2_sha256`
- Sistema de permisos: `Usuario` → `UsuarioRol` → `Rol` → `Permiso` → `Modulo`, niveles 1-4 (VER, CREAR, MODIFICAR, ADMINISTRAR)
- Plantillas usan Jinja2 con la extensión `.jinja2`

## Instalación

Crear el entorno virtual

```bash
python3.14 -m venv .venv
```

Ingresar al entorno virtual

```bash
source venv/bin/activate
```

Actualizar el gestor de paquetes **pip**

```bash
pip install --upgrade pip
```

Instalar las dependencias por medio de **uv**

```bash
uv sync
```

## Configuración

Copiar el archivo de ejemplo `.env.example` a `.env` en la raíz del proyecto y definir las variables de entorno necesarias para la aplicación, por ejemplo:

```bash
cp .env.example .env
```

Crear un archivo `.bashrc` que se ejecute al iniciar la terminal para cargar las variables de entorno y entrar al entorno virtual

## Primer alimentación de la base de datos

Ejecutar el CLI para cargar los datos iniciales de la base de datos

## Uso

Arrancar para desarrollo

```bash
flask run --port=5000
```
