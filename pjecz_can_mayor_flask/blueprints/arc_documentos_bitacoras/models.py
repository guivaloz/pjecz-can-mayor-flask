"""
Arc Documento Bitacora, modelos
"""

from sqlalchemy.orm import Mapped, mapped_column

from pjecz_can_mayor_flask.config.extensions import database
from pjecz_can_mayor_flask.lib.universal_mixin import UniversalMixin


class ArcDocumentoBitacora(database.Model, UniversalMixin):
    """ArcDocumentoBitacora"""

    # Nombre de la tabla
    __tablename__ = "arc_documentos_bitacoras"

    # Clave primaria
    id: Mapped[int] = mapped_column(primary_key=True)

    # Claves foráneas

    # Columnas

    # Hijos

    def __repr__(self):
        """Representación"""
        return f"<ArcDocumentoBitacora {self.id}>"
