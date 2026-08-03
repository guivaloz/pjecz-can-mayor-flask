"""
Solicitudes, vistas
"""

import json

from flask import Blueprint, render_template, request, url_for
from flask_login import login_required

from pjecz_can_mayor_flask.blueprints.arc_solicitudes.models import ArcSolicitud
from pjecz_can_mayor_flask.blueprints.permisos.models import Permiso
from pjecz_can_mayor_flask.blueprints.usuarios.decorators import permission_required
from pjecz_can_mayor_flask.lib.datatables import get_datatable_parameters, output_datatable_json
from pjecz_can_mayor_flask.lib.safe_string import safe_string

MODULO = "ARC SOLICITUDES"

arc_solicitudes = Blueprint("arc_solicitudes", __name__, template_folder="templates")


@arc_solicitudes.before_request
@login_required
@permission_required(MODULO, Permiso.VER)
def before_request():
    """Permiso por defecto"""


@arc_solicitudes.route("/arc_solicitudes/datatable_json", methods=["GET", "POST"])
def datatable_json():
    """DataTable JSON para listado de Solicitudes"""
    # Tomar parámetros de Datatables
    draw, start, rows_per_page = get_datatable_parameters()
    # Consultar
    consulta = ArcSolicitud.query
    # Primero filtrar por columnas propias
    if "estatus" in request.form:
        consulta = consulta.filter_by(estatus=request.form["estatus"])
    else:
        consulta = consulta.filter_by(estatus="A")
    if "num_folio" in request.form:
        num_folio = safe_string(request.form["num_folio"])
        if num_folio != "":
            consulta = consulta.filter(ArcSolicitud.num_folio.contains(num_folio))
    if "estado" in request.form:
        estado = safe_string(request.form["estado"])
        if estado != "":
            consulta = consulta.filter(ArcSolicitud.estado == estado)
    if "arc_documento_id" in request.form:
        try:
            arc_documento_id = int(request.form["arc_documento_id"])
            consulta = consulta.filter(ArcSolicitud.arc_documento_id == arc_documento_id)
        except ValueError:
            pass
    if "autoridad_id" in request.form:
        try:
            autoridad_id = int(request.form["autoridad_id"])
            consulta = consulta.filter(ArcSolicitud.autoridad_id == autoridad_id)
        except ValueError:
            pass
    # Ordenar y paginar
    registros = consulta.order_by(ArcSolicitud.id.desc()).offset(start).limit(rows_per_page).all()
    total = consulta.count()
    # Elaborar datos para DataTable
    data = []
    for resultado in registros:
        data.append(
            {
                "detalle": {
                    "id": resultado.id,
                    "url": url_for("arc_solicitudes.detail", arc_solicitud_id=resultado.id),
                },
                "documento": resultado.arc_documento.expediente,
                "num_folio": resultado.num_folio,
                "estado": resultado.estado,
            }
        )
    # Entregar JSON
    return output_datatable_json(draw, total, data)


@arc_solicitudes.route("/arc_solicitudes")
def list_active():
    """Listado de Solicitudes activas"""
    return render_template(
        "arc_solicitudes/list.jinja2",
        filtros=json.dumps({"estatus": "A"}),
        titulo="Solicitudes",
        estatus="A",
    )


@arc_solicitudes.route("/arc_solicitudes/inactivos")
@permission_required(MODULO, Permiso.ADMINISTRAR)
def list_inactive():
    """Listado de Solicitudes inactivas"""
    return render_template(
        "arc_solicitudes/list.jinja2",
        filtros=json.dumps({"estatus": "B"}),
        titulo="Solicitudes inactivas",
        estatus="B",
    )


@arc_solicitudes.route("/arc_solicitudes/<int:arc_solicitud_id>")
def detail(arc_solicitud_id):
    """Detalle de una Solicitud"""
    arc_solicitud = ArcSolicitud.query.get_or_404(arc_solicitud_id)
    return render_template("arc_solicitudes/detail.jinja2", arc_solicitud=arc_solicitud)
