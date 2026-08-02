"""
Arc Remesa, modelos
"""

from sqlalchemy.orm import Mapped, mapped_column

from pjecz_can_mayor_flask.config.extensions import database
from pjecz_can_mayor_flask.lib.universal_mixin import UniversalMixin


class ArcRemesa(database.Model, UniversalMixin):
    """ArcRemesa"""

    # Nombre de la tabla
    __tablename__ = "arc_remesas"

    # Clave primaria
    id: Mapped[int] = mapped_column(primary_key=True)

    # Claves foráneas

    # Columnas

    # Hijos

    def __repr__(self):
        """Representación"""
        return f"<ArcRemesa {self.id}>"
