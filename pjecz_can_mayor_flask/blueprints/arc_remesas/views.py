"""
Remesas, vistas
"""

import json

from flask import Blueprint, render_template, request, url_for
from flask_login import login_required

from pjecz_can_mayor_flask.blueprints.arc_remesas.models import ArcRemesa
from pjecz_can_mayor_flask.blueprints.permisos.models import Permiso
from pjecz_can_mayor_flask.blueprints.usuarios.decorators import permission_required
from pjecz_can_mayor_flask.lib.datatables import get_datatable_parameters, output_datatable_json
from pjecz_can_mayor_flask.lib.safe_string import safe_string

MODULO = "ARC REMESAS"

arc_remesas = Blueprint("arc_remesas", __name__, template_folder="templates")


@arc_remesas.before_request
@login_required
@permission_required(MODULO, Permiso.VER)
def before_request():
    """Permiso por defecto"""


@arc_remesas.route("/arc_remesas/datatable_json", methods=["GET", "POST"])
def datatable_json():
    """DataTable JSON para listado de Remesas"""
    # Tomar parámetros de Datatables
    draw, start, rows_per_page = get_datatable_parameters()
    # Consultar
    consulta = ArcRemesa.query
    # Primero filtrar por columnas propias
    if "estatus" in request.form:
        consulta = consulta.filter_by(estatus=request.form["estatus"])
    else:
        consulta = consulta.filter_by(estatus="A")
    if "anio" in request.form:
        anio = safe_string(request.form["anio"])
        if anio != "":
            consulta = consulta.filter(ArcRemesa.anio.contains(anio))
    if "estado" in request.form:
        estado = safe_string(request.form["estado"])
        if estado != "":
            consulta = consulta.filter(ArcRemesa.estado == estado)
    if "autoridad_id" in request.form:
        try:
            autoridad_id = int(request.form["autoridad_id"])
            consulta = consulta.filter(ArcRemesa.autoridad_id == autoridad_id)
        except ValueError:
            pass
    if "arc_documento_tipo_id" in request.form:
        try:
            arc_documento_tipo_id = int(request.form["arc_documento_tipo_id"])
            consulta = consulta.filter(ArcRemesa.arc_documento_tipo_id == arc_documento_tipo_id)
        except ValueError:
            pass
    # Ordenar y paginar
    registros = consulta.order_by(ArcRemesa.id.desc()).offset(start).limit(rows_per_page).all()
    total = consulta.count()
    # Elaborar datos para DataTable
    data = []
    for resultado in registros:
        data.append(
            {
                "detalle": {
                    "id": resultado.id,
                    "url": url_for("arc_remesas.detail", arc_remesa_id=resultado.id),
                },
                "anio": resultado.anio,
                "autoridad_clave": resultado.autoridad.clave,
                "num_documentos": resultado.num_documentos,
                "estado": resultado.estado,
            }
        )
    # Entregar JSON
    return output_datatable_json(draw, total, data)


@arc_remesas.route("/arc_remesas")
def list_active():
    """Listado de Remesas activas"""
    return render_template(
        "arc_remesas/list.jinja2",
        filtros=json.dumps({"estatus": "A"}),
        titulo="Remesas",
        estatus="A",
    )


@arc_remesas.route("/arc_remesas/inactivos")
@permission_required(MODULO, Permiso.ADMINISTRAR)
def list_inactive():
    """Listado de Remesas inactivas"""
    return render_template(
        "arc_remesas/list.jinja2",
        filtros=json.dumps({"estatus": "B"}),
        titulo="Remesas inactivas",
        estatus="B",
    )


@arc_remesas.route("/arc_remesas/<int:arc_remesa_id>")
def detail(arc_remesa_id):
    """Detalle de una Remesa"""
    arc_remesa = ArcRemesa.query.get_or_404(arc_remesa_id)
    return render_template("arc_remesas/detail.jinja2", arc_remesa=arc_remesa)
