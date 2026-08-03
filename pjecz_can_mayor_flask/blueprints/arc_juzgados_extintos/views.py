"""
Juzgados Extintos, vistas
"""

import json

from flask import Blueprint, render_template, request, url_for
from flask_login import login_required

from pjecz_can_mayor_flask.blueprints.arc_juzgados_extintos.models import ArcJuzgadoExtinto
from pjecz_can_mayor_flask.blueprints.permisos.models import Permiso
from pjecz_can_mayor_flask.blueprints.usuarios.decorators import permission_required
from pjecz_can_mayor_flask.lib.datatables import get_datatable_parameters, output_datatable_json
from pjecz_can_mayor_flask.lib.safe_string import safe_clave, safe_string

MODULO = "ARC JUZGADOS EXTINTOS"

arc_juzgados_extintos = Blueprint("arc_juzgados_extintos", __name__, template_folder="templates")


@arc_juzgados_extintos.before_request
@login_required
@permission_required(MODULO, Permiso.VER)
def before_request():
    """Permiso por defecto"""


@arc_juzgados_extintos.route("/arc_juzgados_extintos/datatable_json", methods=["GET", "POST"])
def datatable_json():
    """DataTable JSON para listado de Juzgados Extintos"""
    # Tomar parámetros de Datatables
    draw, start, rows_per_page = get_datatable_parameters()
    # Consultar
    consulta = ArcJuzgadoExtinto.query
    # Primero filtrar por columnas propias
    if "estatus" in request.form:
        consulta = consulta.filter_by(estatus=request.form["estatus"])
    else:
        consulta = consulta.filter_by(estatus="A")
    if "clave" in request.form:
        try:
            clave = safe_clave(request.form["clave"])
            if clave != "":
                consulta = consulta.filter(ArcJuzgadoExtinto.clave.contains(clave))
        except ValueError:
            pass
    if "descripcion_corta" in request.form:
        descripcion_corta = safe_string(request.form["descripcion_corta"], save_enie=True)
        if descripcion_corta != "":
            consulta = consulta.filter(ArcJuzgadoExtinto.descripcion_corta.contains(descripcion_corta))
    if "distrito_id" in request.form:
        try:
            distrito_id = int(request.form["distrito_id"])
            consulta = consulta.filter(ArcJuzgadoExtinto.distrito_id == distrito_id)
        except ValueError:
            pass
    # Ordenar y paginar
    registros = consulta.order_by(ArcJuzgadoExtinto.clave).offset(start).limit(rows_per_page).all()
    total = consulta.count()
    # Elaborar datos para DataTable
    data = []
    for resultado in registros:
        data.append(
            {
                "detalle": {
                    "clave": resultado.clave,
                    "url": url_for("arc_juzgados_extintos.detail", arc_juzgado_extinto_id=resultado.id),
                },
                "descripcion_corta": resultado.descripcion_corta,
                "distrito_clave": resultado.distrito.clave,
            }
        )
    # Entregar JSON
    return output_datatable_json(draw, total, data)


@arc_juzgados_extintos.route("/arc_juzgados_extintos")
def list_active():
    """Listado de Juzgados Extintos activos"""
    return render_template(
        "arc_juzgados_extintos/list.jinja2",
        filtros=json.dumps({"estatus": "A"}),
        titulo="Juzgados Extintos",
        estatus="A",
    )


@arc_juzgados_extintos.route("/arc_juzgados_extintos/inactivos")
@permission_required(MODULO, Permiso.ADMINISTRAR)
def list_inactive():
    """Listado de Juzgados Extintos inactivos"""
    return render_template(
        "arc_juzgados_extintos/list.jinja2",
        filtros=json.dumps({"estatus": "B"}),
        titulo="Juzgados Extintos inactivos",
        estatus="B",
    )


@arc_juzgados_extintos.route("/arc_juzgados_extintos/<int:arc_juzgado_extinto_id>")
def detail(arc_juzgado_extinto_id):
    """Detalle de un Juzgado Extinto"""
    arc_juzgado_extinto = ArcJuzgadoExtinto.query.get_or_404(arc_juzgado_extinto_id)
    return render_template("arc_juzgados_extintos/detail.jinja2", arc_juzgado_extinto=arc_juzgado_extinto)
