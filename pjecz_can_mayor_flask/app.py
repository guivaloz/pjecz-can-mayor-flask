"""
PJECZ Can Mayor Flask Application
"""

from flask import Flask

from pjecz_can_mayor_flask.blueprints.autoridades.views import autoridades
from pjecz_can_mayor_flask.blueprints.bitacoras.views import bitacoras
from pjecz_can_mayor_flask.blueprints.distritos.views import distritos
from pjecz_can_mayor_flask.blueprints.entradas_salidas.views import entradas_salidas
from pjecz_can_mayor_flask.blueprints.modulos.views import modulos
from pjecz_can_mayor_flask.blueprints.permisos.views import permisos
from pjecz_can_mayor_flask.blueprints.roles.views import roles
from pjecz_can_mayor_flask.blueprints.sistemas.views import sistemas
from pjecz_can_mayor_flask.blueprints.tareas.views import tareas
from pjecz_can_mayor_flask.blueprints.usuarios.models import Usuario
from pjecz_can_mayor_flask.blueprints.usuarios.views import usuarios
from pjecz_can_mayor_flask.blueprints.usuarios_roles.views import usuarios_roles
from pjecz_can_mayor_flask.config.extensions import authentication, csrf, database, login_manager, moment
from pjecz_can_mayor_flask.config.settings import Settings


def create_app():
    """
    Create and configure the Flask application.
    """
    app = Flask(__name__)
    app.add_url_rule("/favicon.ico", endpoint="sistemas.favicon")
    app.config.from_object(Settings())

    # Register blueprints
    app.register_blueprint(autoridades)
    app.register_blueprint(bitacoras)
    app.register_blueprint(distritos)
    app.register_blueprint(entradas_salidas)
    app.register_blueprint(modulos)
    app.register_blueprint(permisos)
    app.register_blueprint(roles)
    app.register_blueprint(sistemas)
    app.register_blueprint(tareas)
    app.register_blueprint(usuarios)
    app.register_blueprint(usuarios_roles)

    # Inicializar extensiones
    csrf.init_app(app)
    database.init_app(app)
    login_manager.init_app(app)
    moment.init_app(app)

    # Cargar el modelo de usuario para la autenticación
    authentication(Usuario)

    return app
