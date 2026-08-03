"""
Documentos, vistas
"""

import json

from flask import Blueprint, render_template, request, url_for
from flask_login import login_required

from pjecz_can_mayor_flask.blueprints.arc_documentos.models import ArcDocumento
from pjecz_can_mayor_flask.blueprints.permisos.models import Permiso
from pjecz_can_mayor_flask.blueprints.usuarios.decorators import permission_required
from pjecz_can_mayor_flask.lib.datatables import get_datatable_parameters, output_datatable_json
from pjecz_can_mayor_flask.lib.safe_string import safe_string

MODULO = "ARC DOCUMENTOS"

arc_documentos = Blueprint("arc_documentos", __name__, template_folder="templates")


@arc_documentos.before_request
@login_required
@permission_required(MODULO, Permiso.VER)
def before_request():
    """Permiso por defecto"""


@arc_documentos.route("/arc_documentos/datatable_json", methods=["GET", "POST"])
def datatable_json():
    """DataTable JSON para listado de Documentos"""
    # Tomar parámetros de Datatables
    draw, start, rows_per_page = get_datatable_parameters()
    # Consultar
    consulta = ArcDocumento.query
    # Primero filtrar por columnas propias
    if "estatus" in request.form:
        consulta = consulta.filter_by(estatus=request.form["estatus"])
    else:
        consulta = consulta.filter_by(estatus="A")
    if "expediente" in request.form:
        expediente = safe_string(request.form["expediente"])
        if expediente != "":
            consulta = consulta.filter(ArcDocumento.expediente.contains(expediente))
    if "actor" in request.form:
        actor = safe_string(request.form["actor"], save_enie=True)
        if actor != "":
            consulta = consulta.filter(ArcDocumento.actor.contains(actor))
    if "demandado" in request.form:
        demandado = safe_string(request.form["demandado"], save_enie=True)
        if demandado != "":
            consulta = consulta.filter(ArcDocumento.demandado.contains(demandado))
    if "juicio" in request.form:
        juicio = safe_string(request.form["juicio"], save_enie=True)
        if juicio != "":
            consulta = consulta.filter(ArcDocumento.juicio.contains(juicio))
    if "ubicacion" in request.form:
        ubicacion = safe_string(request.form["ubicacion"])
        if ubicacion != "":
            consulta = consulta.filter(ArcDocumento.ubicacion == ubicacion)
    if "autoridad_id" in request.form:
        try:
            autoridad_id = int(request.form["autoridad_id"])
            consulta = consulta.filter(ArcDocumento.autoridad_id == autoridad_id)
        except ValueError:
            pass
    if "arc_documento_tipo_id" in request.form:
        try:
            arc_documento_tipo_id = int(request.form["arc_documento_tipo_id"])
            consulta = consulta.filter(ArcDocumento.arc_documento_tipo_id == arc_documento_tipo_id)
        except ValueError:
            pass
    if "arc_juzgado_origen_id" in request.form:
        try:
            arc_juzgado_origen_id = int(request.form["arc_juzgado_origen_id"])
            consulta = consulta.filter(ArcDocumento.arc_juzgado_origen_id == arc_juzgado_origen_id)
        except ValueError:
            pass
    # Ordenar y paginar
    registros = consulta.order_by(ArcDocumento.expediente).offset(start).limit(rows_per_page).all()
    total = consulta.count()
    # Elaborar datos para DataTable
    data = []
    for resultado in registros:
        data.append(
            {
                "detalle": {
                    "expediente": resultado.expediente,
                    "url": url_for("arc_documentos.detail", arc_documento_id=resultado.id),
                },
                "actor": resultado.actor,
                "demandado": resultado.demandado,
                "juicio": resultado.juicio,
                "tipo": resultado.arc_documento_tipo.nombre,
                "ubicacion": resultado.ubicacion,
            }
        )
    # Entregar JSON
    return output_datatable_json(draw, total, data)


@arc_documentos.route("/arc_documentos")
def list_active():
    """Listado de Documentos activos"""
    return render_template(
        "arc_documentos/list.jinja2",
        filtros=json.dumps({"estatus": "A"}),
        titulo="Documentos",
        estatus="A",
    )


@arc_documentos.route("/arc_documentos/inactivos")
@permission_required(MODULO, Permiso.ADMINISTRAR)
def list_inactive():
    """Listado de Documentos inactivos"""
    return render_template(
        "arc_documentos/list.jinja2",
        filtros=json.dumps({"estatus": "B"}),
        titulo="Documentos inactivos",
        estatus="B",
    )


@arc_documentos.route("/arc_documentos/<int:arc_documento_id>")
def detail(arc_documento_id):
    """Detalle de un Documento"""
    arc_documento = ArcDocumento.query.get_or_404(arc_documento_id)
    return render_template("arc_documentos/detail.jinja2", arc_documento=arc_documento)
