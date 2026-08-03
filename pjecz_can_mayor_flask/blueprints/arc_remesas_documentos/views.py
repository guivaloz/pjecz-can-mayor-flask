"""
Documentos de Remesas, vistas
"""

import json

from flask import Blueprint, render_template, request, url_for
from flask_login import login_required

from pjecz_can_mayor_flask.blueprints.arc_remesas_documentos.models import ArcRemesaDocumento
from pjecz_can_mayor_flask.blueprints.permisos.models import Permiso
from pjecz_can_mayor_flask.blueprints.usuarios.decorators import permission_required
from pjecz_can_mayor_flask.lib.datatables import get_datatable_parameters, output_datatable_json
from pjecz_can_mayor_flask.lib.safe_string import safe_string

MODULO = "ARC REMESAS DOCUMENTOS"

arc_remesas_documentos = Blueprint("arc_remesas_documentos", __name__, template_folder="templates")


@arc_remesas_documentos.before_request
@login_required
@permission_required(MODULO, Permiso.VER)
def before_request():
    """Permiso por defecto"""


@arc_remesas_documentos.route("/arc_remesas_documentos/datatable_json", methods=["GET", "POST"])
def datatable_json():
    """DataTable JSON para listado de Documentos de Remesas"""
    # Tomar parámetros de Datatables
    draw, start, rows_per_page = get_datatable_parameters()
    # Consultar
    consulta = ArcRemesaDocumento.query
    # Primero filtrar por columnas propias
    if "estatus" in request.form:
        consulta = consulta.filter_by(estatus=request.form["estatus"])
    else:
        consulta = consulta.filter_by(estatus="A")
    if "anomalia" in request.form:
        anomalia = safe_string(request.form["anomalia"])
        if anomalia != "":
            consulta = consulta.filter(ArcRemesaDocumento.anomalia == anomalia)
    if "tipo_juzgado" in request.form:
        tipo_juzgado = safe_string(request.form["tipo_juzgado"])
        if tipo_juzgado != "":
            consulta = consulta.filter(ArcRemesaDocumento.tipo_juzgado == tipo_juzgado)
    if "arc_documento_id" in request.form:
        try:
            arc_documento_id = int(request.form["arc_documento_id"])
            consulta = consulta.filter(ArcRemesaDocumento.arc_documento_id == arc_documento_id)
        except ValueError:
            pass
    if "arc_remesa_id" in request.form:
        try:
            arc_remesa_id = int(request.form["arc_remesa_id"])
            consulta = consulta.filter(ArcRemesaDocumento.arc_remesa_id == arc_remesa_id)
        except ValueError:
            pass
    # Ordenar y paginar
    registros = consulta.order_by(ArcRemesaDocumento.id.desc()).offset(start).limit(rows_per_page).all()
    total = consulta.count()
    # Elaborar datos para DataTable
    data = []
    for resultado in registros:
        data.append(
            {
                "detalle": {
                    "id": resultado.id,
                    "url": url_for("arc_remesas_documentos.detail", arc_remesa_documento_id=resultado.id),
                },
                "documento": resultado.arc_documento.expediente,
                "remesa": resultado.arc_remesa_id,
                "fojas": resultado.fojas,
                "anomalia": resultado.anomalia,
                "tipo_juzgado": resultado.tipo_juzgado,
            }
        )
    # Entregar JSON
    return output_datatable_json(draw, total, data)


@arc_remesas_documentos.route("/arc_remesas_documentos")
def list_active():
    """Listado de Documentos de Remesas activos"""
    return render_template(
        "arc_remesas_documentos/list.jinja2",
        filtros=json.dumps({"estatus": "A"}),
        titulo="Documentos de Remesas",
        estatus="A",
    )


@arc_remesas_documentos.route("/arc_remesas_documentos/inactivos")
@permission_required(MODULO, Permiso.ADMINISTRAR)
def list_inactive():
    """Listado de Documentos de Remesas inactivos"""
    return render_template(
        "arc_remesas_documentos/list.jinja2",
        filtros=json.dumps({"estatus": "B"}),
        titulo="Documentos de Remesas inactivos",
        estatus="B",
    )


@arc_remesas_documentos.route("/arc_remesas_documentos/<int:arc_remesa_documento_id>")
def detail(arc_remesa_documento_id):
    """Detalle de un Documento de Remesa"""
    arc_remesa_documento = ArcRemesaDocumento.query.get_or_404(arc_remesa_documento_id)
    return render_template("arc_remesas_documentos/detail.jinja2", arc_remesa_documento=arc_remesa_documento)
