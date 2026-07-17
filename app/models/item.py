from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Enum as SAEnum
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum


class TipoItem(str, enum.Enum):
    ARMA = "arma"
    ARMADURA = "armadura"
    MASCOTA = "mascota"
    CONSUMIBLE = "consumible"
    TITULO = "titulo"


class Rareza(str, enum.Enum):
    COMUN = "comun"
    RARO = "raro"
    EPICO = "epico"
    LEGENDARIO = "legendario"


class Item(Base):
    __tablename__ = "items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nombre = Column(String(100), nullable=False)
    tipo = Column(SAEnum(TipoItem), nullable=False)
    bono_fuerza = Column(Integer, default=0, nullable=False)
    bono_defensa = Column(Integer, default=0, nullable=False)
    bono_velocidad = Column(Integer, default=0, nullable=False)
    precio_monedas = Column(Integer, default=0, nullable=False)
    rareza = Column(SAEnum(Rareza), default=Rareza.COMUN, nullable=False)

    # Relaciones
    inventarios = relationship("InventarioUsuario", back_populates="item", lazy="raise_on_sql")


class InventarioUsuario(Base):
    __tablename__ = "inventario_usuario"

    id = Column(Integer, primary_key=True, autoincrement=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    usuario = relationship("Usuario", back_populates="inventario", lazy="raise_on_sql")

    item_id = Column(Integer, ForeignKey("items.id"), nullable=False)
    item = relationship("Item", back_populates="inventarios", lazy="raise_on_sql")

    equipado = Column(Boolean, default=False, nullable=False)
    cantidad = Column(Integer, default=1, nullable=False)
