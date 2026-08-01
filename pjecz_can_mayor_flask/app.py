"""
PJECZ Can Mayor Flask Application
"""

from flask import Flask

from pjecz_can_mayor_flask.config.extensions import authentication, csrf, database, login_manager, moment
from pjecz_can_mayor_flask.config.settings import Settings


def create_app():
    """
    Create and configure the Flask application.
    """
    app = Flask(__name__)
    app.add_url_rule("/favicon.ico", endpoint="sistemas.favicon")
    app.config.from_object(Settings())

    # Load configuration settings
    app.config.from_object('config.Config')

    # TODO: Register blueprints

    # Inicializar extensiones
    csrf.init_app(app)
    database.init_app(app)
    login_manager.init_app(app)
    moment.init_app(app)

    return app
