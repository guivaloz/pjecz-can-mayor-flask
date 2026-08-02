"""
Arc Juzgado Extinto, modelos
"""

from sqlalchemy.orm import Mapped, mapped_column

from pjecz_can_mayor_flask.config.extensions import database
from pjecz_can_mayor_flask.lib.universal_mixin import UniversalMixin


class ArcJuzgadoExtinto(database.Model, UniversalMixin):
    """ArcJuzgadoExtinto"""

    # Nombre de la tabla
    __tablename__ = "arc_juzgados_extintos"

    # Clave primaria
    id: Mapped[int] = mapped_column(primary_key=True)

    # Claves foráneas

    # Columnas

    # Hijos

    def __repr__(self):
        """Representación"""
        return f"<ArcJuzgadoExtinto {self.id}>"
