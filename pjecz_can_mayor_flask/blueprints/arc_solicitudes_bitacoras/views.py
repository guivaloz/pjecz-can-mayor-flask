"""
Bitácoras de Solicitudes, vistas
"""

import json

from flask import Blueprint, render_template, request, url_for
from flask_login import login_required

from pjecz_can_mayor_flask.blueprints.arc_solicitudes_bitacoras.models import ArcSolicitudBitacora
from pjecz_can_mayor_flask.blueprints.permisos.models import Permiso
from pjecz_can_mayor_flask.blueprints.usuarios.decorators import permission_required
from pjecz_can_mayor_flask.lib.datatables import get_datatable_parameters, output_datatable_json
from pjecz_can_mayor_flask.lib.safe_string import safe_string

MODULO = "ARC SOLICITUDES BITACORAS"

arc_solicitudes_bitacoras = Blueprint("arc_solicitudes_bitacoras", __name__, template_folder="templates")


@arc_solicitudes_bitacoras.before_request
@login_required
@permission_required(MODULO, Permiso.VER)
def before_request():
    """Permiso por defecto"""


@arc_solicitudes_bitacoras.route("/arc_solicitudes_bitacoras/datatable_json", methods=["GET", "POST"])
def datatable_json():
    """DataTable JSON para listado de Bitácoras de Solicitudes"""
    # Tomar parámetros de Datatables
    draw, start, rows_per_page = get_datatable_parameters()
    # Consultar
    consulta = ArcSolicitudBitacora.query
    # Primero filtrar por columnas propias
    if "estatus" in request.form:
        consulta = consulta.filter_by(estatus=request.form["estatus"])
    else:
        consulta = consulta.filter_by(estatus="A")
    if "accion" in request.form:
        accion = safe_string(request.form["accion"])
        if accion != "":
            consulta = consulta.filter(ArcSolicitudBitacora.accion == accion)
    if "arc_solicitud_id" in request.form:
        try:
            arc_solicitud_id = int(request.form["arc_solicitud_id"])
            consulta = consulta.filter(ArcSolicitudBitacora.arc_solicitud_id == arc_solicitud_id)
        except ValueError:
            pass
    if "usuario_id" in request.form:
        try:
            usuario_id = int(request.form["usuario_id"])
            consulta = consulta.filter(ArcSolicitudBitacora.usuario_id == usuario_id)
        except ValueError:
            pass
    # Ordenar y paginar
    registros = consulta.order_by(ArcSolicitudBitacora.id.desc()).offset(start).limit(rows_per_page).all()
    total = consulta.count()
    # Elaborar datos para DataTable
    data = []
    for resultado in registros:
        data.append(
            {
                "detalle": {
                    "creado": resultado.creado.strftime("%Y-%m-%d %H:%M:%S"),
                    "url": url_for("arc_solicitudes_bitacoras.detail", arc_solicitud_bitacora_id=resultado.id),
                },
                "solicitud": resultado.arc_solicitud_id,
                "usuario": resultado.usuario.email,
                "accion": resultado.accion,
            }
        )
    # Entregar JSON
    return output_datatable_json(draw, total, data)


@arc_solicitudes_bitacoras.route("/arc_solicitudes_bitacoras")
def list_active():
    """Listado de Bitácoras de Solicitudes activas"""
    return render_template(
        "arc_solicitudes_bitacoras/list.jinja2",
        filtros=json.dumps({"estatus": "A"}),
        titulo="Bitácoras de Solicitudes",
        estatus="A",
    )


@arc_solicitudes_bitacoras.route("/arc_solicitudes_bitacoras/inactivos")
@permission_required(MODULO, Permiso.ADMINISTRAR)
def list_inactive():
    """Listado de Bitácoras de Solicitudes inactivas"""
    return render_template(
        "arc_solicitudes_bitacoras/list.jinja2",
        filtros=json.dumps({"estatus": "B"}),
        titulo="Bitácoras de Solicitudes inactivas",
        estatus="B",
    )


@arc_solicitudes_bitacoras.route("/arc_solicitudes_bitacoras/<int:arc_solicitud_bitacora_id>")
def detail(arc_solicitud_bitacora_id):
    """Detalle de una Bitácora de Solicitud"""
    arc_solicitud_bitacora = ArcSolicitudBitacora.query.get_or_404(arc_solicitud_bitacora_id)
    return render_template("arc_solicitudes_bitacoras/detail.jinja2", arc_solicitud_bitacora=arc_solicitud_bitacora)
