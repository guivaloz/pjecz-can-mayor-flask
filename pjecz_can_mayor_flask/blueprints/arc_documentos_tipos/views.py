"""
Tipos de Documentos, vistas
"""

import json

from flask import Blueprint, render_template, request, url_for
from flask_login import login_required

from pjecz_can_mayor_flask.blueprints.arc_documentos_tipos.models import ArcDocumentoTipo
from pjecz_can_mayor_flask.blueprints.permisos.models import Permiso
from pjecz_can_mayor_flask.blueprints.usuarios.decorators import permission_required
from pjecz_can_mayor_flask.lib.datatables import get_datatable_parameters, output_datatable_json
from pjecz_can_mayor_flask.lib.safe_string import safe_string

MODULO = "ARC DOCUMENTOS TIPOS"

arc_documentos_tipos = Blueprint("arc_documentos_tipos", __name__, template_folder="templates")


@arc_documentos_tipos.before_request
@login_required
@permission_required(MODULO, Permiso.VER)
def before_request():
    """Permiso por defecto"""


@arc_documentos_tipos.route("/arc_documentos_tipos/datatable_json", methods=["GET", "POST"])
def datatable_json():
    """DataTable JSON para listado de Tipos de Documentos"""
    # Tomar parámetros de Datatables
    draw, start, rows_per_page = get_datatable_parameters()
    # Consultar
    consulta = ArcDocumentoTipo.query
    # Primero filtrar por columnas propias
    if "estatus" in request.form:
        consulta = consulta.filter_by(estatus=request.form["estatus"])
    else:
        consulta = consulta.filter_by(estatus="A")
    if "nombre" in request.form:
        nombre = safe_string(request.form["nombre"], save_enie=True)
        if nombre != "":
            consulta = consulta.filter(ArcDocumentoTipo.nombre.contains(nombre))
    # Ordenar y paginar
    registros = consulta.order_by(ArcDocumentoTipo.nombre).offset(start).limit(rows_per_page).all()
    total = consulta.count()
    # Elaborar datos para DataTable
    data = []
    for resultado in registros:
        data.append(
            {
                "detalle": {
                    "nombre": resultado.nombre,
                    "url": url_for("arc_documentos_tipos.detail", arc_documento_tipo_id=resultado.id),
                },
            }
        )
    # Entregar JSON
    return output_datatable_json(draw, total, data)


@arc_documentos_tipos.route("/arc_documentos_tipos")
def list_active():
    """Listado de Tipos de Documentos activos"""
    return render_template(
        "arc_documentos_tipos/list.jinja2",
        filtros=json.dumps({"estatus": "A"}),
        titulo="Tipos de Documentos",
        estatus="A",
    )


@arc_documentos_tipos.route("/arc_documentos_tipos/inactivos")
@permission_required(MODULO, Permiso.ADMINISTRAR)
def list_inactive():
    """Listado de Tipos de Documentos inactivos"""
    return render_template(
        "arc_documentos_tipos/list.jinja2",
        filtros=json.dumps({"estatus": "B"}),
        titulo="Tipos de Documentos inactivos",
        estatus="B",
    )


@arc_documentos_tipos.route("/arc_documentos_tipos/<int:arc_documento_tipo_id>")
def detail(arc_documento_tipo_id):
    """Detalle de un Tipo de Documento"""
    arc_documento_tipo = ArcDocumentoTipo.query.get_or_404(arc_documento_tipo_id)
    return render_template("arc_documentos_tipos/detail.jinja2", arc_documento_tipo=arc_documento_tipo)
