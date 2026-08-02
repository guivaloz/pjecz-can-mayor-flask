"""
Arc Remesa Documento, modelos
"""

from sqlalchemy.orm import Mapped, mapped_column

from pjecz_can_mayor_flask.config.extensions import database
from pjecz_can_mayor_flask.lib.universal_mixin import UniversalMixin


class ArcRemesaDocumento(database.Model, UniversalMixin):
    """ArcRemesaDocumento"""

    # Nombre de la tabla
    __tablename__ = "arc_remesas_documentos"

    # Clave primaria
    id: Mapped[int] = mapped_column(primary_key=True)

    # Claves foráneas

    # Columnas

    # Hijos

    def __repr__(self):
        """Representación"""
        return f"<ArcRemesaDocumento {self.id}>"
