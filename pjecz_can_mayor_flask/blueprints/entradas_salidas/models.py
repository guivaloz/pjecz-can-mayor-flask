"""
Entradas-Salidas
"""

from sqlalchemy import Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from pjecz_can_mayor_flask.config.extensions import database
from pjecz_can_mayor_flask.lib.universal_mixin import UniversalMixin


class EntradaSalida(database.Model, UniversalMixin):
    """Entrada-Salida"""

    TIPOS: dict[str, str]

    # Nombre de la tabla
    __tablename__ = "entradas_salidas"

    # Clave primaria
    id: Mapped[int] = mapped_column(primary_key=True)

    # Claves foráneas
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))
    usuario: Mapped["Usuario"] = relationship(back_populates="entradas_salidas")

    # Columnas
    tipo: Mapped[str]
    direccion_ip: Mapped[str] = mapped_column(String(64))

    def __init__(self):
        """Constructor"""
        super().__init__()
        self.TIPOS = {
            "INGRESO": "Ingresó",
            "SALIO": "Salió",
        }
        self.tipo = mapped_column(Enum(*self.TIPOS, name="entradas_salidas_tipos", native_enum=False), index=True)

    def __repr__(self):
        """Representación"""
        return f"<EntradaSalida {self.id}>"
