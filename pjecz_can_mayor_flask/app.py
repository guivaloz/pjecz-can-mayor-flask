"""
PJECZ Can Mayor Flask Application
"""

from flask import Flask


def create_app():
    """
    Create and configure the Flask application.
    """
    app = Flask(__name__)

    # Load configuration settings
    app.config.from_object('config.Config')

    # TODO: Register blueprints

    return app
