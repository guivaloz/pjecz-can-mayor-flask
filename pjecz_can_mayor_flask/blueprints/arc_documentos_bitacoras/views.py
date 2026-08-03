"""
Bitácoras de Documentos, vistas
"""

import json

from flask import Blueprint, render_template, request, url_for
from flask_login import login_required

from pjecz_can_mayor_flask.blueprints.arc_documentos_bitacoras.models import ArcDocumentoBitacora
from pjecz_can_mayor_flask.blueprints.permisos.models import Permiso
from pjecz_can_mayor_flask.blueprints.usuarios.decorators import permission_required
from pjecz_can_mayor_flask.lib.datatables import get_datatable_parameters, output_datatable_json
from pjecz_can_mayor_flask.lib.safe_string import safe_string

MODULO = "ARC DOCUMENTOS BITACORAS"

arc_documentos_bitacoras = Blueprint("arc_documentos_bitacoras", __name__, template_folder="templates")


@arc_documentos_bitacoras.before_request
@login_required
@permission_required(MODULO, Permiso.VER)
def before_request():
    """Permiso por defecto"""


@arc_documentos_bitacoras.route("/arc_documentos_bitacoras/datatable_json", methods=["GET", "POST"])
def datatable_json():
    """DataTable JSON para listado de Bitácoras de Documentos"""
    # Tomar parámetros de Datatables
    draw, start, rows_per_page = get_datatable_parameters()
    # Consultar
    consulta = ArcDocumentoBitacora.query
    # Primero filtrar por columnas propias
    if "estatus" in request.form:
        consulta = consulta.filter_by(estatus=request.form["estatus"])
    else:
        consulta = consulta.filter_by(estatus="A")
    if "accion" in request.form:
        accion = safe_string(request.form["accion"])
        if accion != "":
            consulta = consulta.filter(ArcDocumentoBitacora.accion == accion)
    if "arc_documento_id" in request.form:
        try:
            arc_documento_id = int(request.form["arc_documento_id"])
            consulta = consulta.filter(ArcDocumentoBitacora.arc_documento_id == arc_documento_id)
        except ValueError:
            pass
    if "usuario_id" in request.form:
        try:
            usuario_id = int(request.form["usuario_id"])
            consulta = consulta.filter(ArcDocumentoBitacora.usuario_id == usuario_id)
        except ValueError:
            pass
    # Ordenar y paginar
    registros = consulta.order_by(ArcDocumentoBitacora.id.desc()).offset(start).limit(rows_per_page).all()
    total = consulta.count()
    # Elaborar datos para DataTable
    data = []
    for resultado in registros:
        data.append(
            {
                "detalle": {
                    "creado": resultado.creado.strftime("%Y-%m-%d %H:%M:%S"),
                    "url": url_for("arc_documentos_bitacoras.detail", arc_documento_bitacora_id=resultado.id),
                },
                "documento": resultado.arc_documento.expediente,
                "usuario": resultado.usuario.email,
                "accion": resultado.accion,
                "fojas": resultado.fojas,
            }
        )
    # Entregar JSON
    return output_datatable_json(draw, total, data)


@arc_documentos_bitacoras.route("/arc_documentos_bitacoras")
def list_active():
    """Listado de Bitácoras de Documentos activas"""
    return render_template(
        "arc_documentos_bitacoras/list.jinja2",
        filtros=json.dumps({"estatus": "A"}),
        titulo="Bitácoras de Documentos",
        estatus="A",
    )


@arc_documentos_bitacoras.route("/arc_documentos_bitacoras/inactivos")
@permission_required(MODULO, Permiso.ADMINISTRAR)
def list_inactive():
    """Listado de Bitácoras de Documentos inactivas"""
    return render_template(
        "arc_documentos_bitacoras/list.jinja2",
        filtros=json.dumps({"estatus": "B"}),
        titulo="Bitácoras de Documentos inactivas",
        estatus="B",
    )


@arc_documentos_bitacoras.route("/arc_documentos_bitacoras/<int:arc_documento_bitacora_id>")
def detail(arc_documento_bitacora_id):
    """Detalle de una Bitácora de Documento"""
    arc_documento_bitacora = ArcDocumentoBitacora.query.get_or_404(arc_documento_bitacora_id)
    return render_template("arc_documentos_bitacoras/detail.jinja2", arc_documento_bitacora=arc_documento_bitacora)
