"""
CLI Arc Archivos
"""

import os
from datetime import datetime, timedelta

import pytz
from dotenv import load_dotenv
from rich.console import Console
from typer import Typer

from pjecz_can_mayor_flask.app import create_app
from pjecz_can_mayor_flask.blueprints.usuarios.models import Usuario

# Inicializar la aplicación
app = create_app()
app.app_context().push()

arc_archivos = Typer()


@arc_archivos.command()
def pasar_al_historial():
    """Pasar al historial las solicitudes y remesas con mucha antigüedad habiendo sido procesadas correctamente"""
