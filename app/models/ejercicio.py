from sqlalchemy import Column, Integer, String, Text, Enum as SAEnum
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum


class TipoEfecto(str, enum.Enum):
    DANO_FISICO = "daño_fisico"
    CRITICO = "critico"
    ESCUDO = "escudo"
    MAGIA = "magia"
    RECUPERACION = "recuperacion"


class Ejercicio(Base):
    __tablename__ = "ejercicios"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nombre = Column(String(50), nullable=False, unique=True)
    tipo_efecto = Column(SAEnum(TipoEfecto), nullable=False)
    valor_base = Column(Integer, default=10, nullable=False)  # daño/efecto base por repetición
    descripcion = Column(Text, nullable=True)

    # Relaciones
    detalles_entrenamiento = relationship("EntrenamientoDetalle", back_populates="ejercicio", lazy="raise_on_sql")
