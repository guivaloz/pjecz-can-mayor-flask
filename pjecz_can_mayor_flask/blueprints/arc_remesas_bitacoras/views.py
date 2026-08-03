"""
Bitácoras de Remesas, vistas
"""

import json

from flask import Blueprint, render_template, request, url_for
from flask_login import login_required

from pjecz_can_mayor_flask.blueprints.arc_remesas_bitacoras.models import ArcRemesaBitacora
from pjecz_can_mayor_flask.blueprints.permisos.models import Permiso
from pjecz_can_mayor_flask.blueprints.usuarios.decorators import permission_required
from pjecz_can_mayor_flask.lib.datatables import get_datatable_parameters, output_datatable_json
from pjecz_can_mayor_flask.lib.safe_string import safe_string

MODULO = "ARC REMESAS BITACORAS"

arc_remesas_bitacoras = Blueprint("arc_remesas_bitacoras", __name__, template_folder="templates")


@arc_remesas_bitacoras.before_request
@login_required
@permission_required(MODULO, Permiso.VER)
def before_request():
    """Permiso por defecto"""


@arc_remesas_bitacoras.route("/arc_remesas_bitacoras/datatable_json", methods=["GET", "POST"])
def datatable_json():
    """DataTable JSON para listado de Bitácoras de Remesas"""
    # Tomar parámetros de Datatables
    draw, start, rows_per_page = get_datatable_parameters()
    # Consultar
    consulta = ArcRemesaBitacora.query
    # Primero filtrar por columnas propias
    if "estatus" in request.form:
        consulta = consulta.filter_by(estatus=request.form["estatus"])
    else:
        consulta = consulta.filter_by(estatus="A")
    if "accion" in request.form:
        accion = safe_string(request.form["accion"])
        if accion != "":
            consulta = consulta.filter(ArcRemesaBitacora.accion == accion)
    if "arc_remesa_id" in request.form:
        try:
            arc_remesa_id = int(request.form["arc_remesa_id"])
            consulta = consulta.filter(ArcRemesaBitacora.arc_remesa_id == arc_remesa_id)
        except ValueError:
            pass
    if "usuario_id" in request.form:
        try:
            usuario_id = int(request.form["usuario_id"])
            consulta = consulta.filter(ArcRemesaBitacora.usuario_id == usuario_id)
        except ValueError:
            pass
    # Ordenar y paginar
    registros = consulta.order_by(ArcRemesaBitacora.id.desc()).offset(start).limit(rows_per_page).all()
    total = consulta.count()
    # Elaborar datos para DataTable
    data = []
    for resultado in registros:
        data.append(
            {
                "detalle": {
                    "creado": resultado.creado.strftime("%Y-%m-%d %H:%M:%S"),
                    "url": url_for("arc_remesas_bitacoras.detail", arc_remesa_bitacora_id=resultado.id),
                },
                "remesa": resultado.arc_remesa_id,
                "usuario": resultado.usuario.email,
                "accion": resultado.accion,
            }
        )
    # Entregar JSON
    return output_datatable_json(draw, total, data)


@arc_remesas_bitacoras.route("/arc_remesas_bitacoras")
def list_active():
    """Listado de Bitácoras de Remesas activas"""
    return render_template(
        "arc_remesas_bitacoras/list.jinja2",
        filtros=json.dumps({"estatus": "A"}),
        titulo="Bitácoras de Remesas",
        estatus="A",
    )


@arc_remesas_bitacoras.route("/arc_remesas_bitacoras/inactivos")
@permission_required(MODULO, Permiso.ADMINISTRAR)
def list_inactive():
    """Listado de Bitácoras de Remesas inactivas"""
    return render_template(
        "arc_remesas_bitacoras/list.jinja2",
        filtros=json.dumps({"estatus": "B"}),
        titulo="Bitácoras de Remesas inactivas",
        estatus="B",
    )


@arc_remesas_bitacoras.route("/arc_remesas_bitacoras/<int:arc_remesa_bitacora_id>")
def detail(arc_remesa_bitacora_id):
    """Detalle de una Bitácora de Remesa"""
    arc_remesa_bitacora = ArcRemesaBitacora.query.get_or_404(arc_remesa_bitacora_id)
    return render_template("arc_remesas_bitacoras/detail.jinja2", arc_remesa_bitacora=arc_remesa_bitacora)
