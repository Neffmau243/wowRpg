from sqlalchemy import Column, Integer, String, Date, Enum as SAEnum, ForeignKey, JSON, Text
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum


class Dificultad(str, enum.Enum):
    FACIL = "facil"
    MEDIA = "media"
    DIFICIL = "dificil"


class Mazmorra(Base):
    __tablename__ = "mazmorras"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nombre = Column(String(100), nullable=False)
    fecha_disponible = Column(Date, nullable=True)  # mazmorra diaria
    numero_pisos = Column(Integer, default=1, nullable=False)
    dificultad = Column(SAEnum(Dificultad), default=Dificultad.FACIL, nullable=False)

    # Relaciones
    enemigos = relationship("Enemigo", back_populates="mazmorra", lazy="raise_on_sql")
    pisos = relationship(
        "PisoMazmorra", back_populates="mazmorra",
        lazy="raise_on_sql", order_by="PisoMazmorra.numero_piso",
        cascade="all, delete-orphan",
    )


class PisoMazmorra(Base):
    __tablename__ = "pisos_mazmorra"

    id = Column(Integer, primary_key=True, autoincrement=True)
    mazmorra_id = Column(Integer, ForeignKey("mazmorras.id"), nullable=False)
    mazmorra = relationship("Mazmorra", back_populates="pisos", lazy="raise_on_sql")

    numero_piso = Column(Integer, nullable=False)
    ejercicios_requeridos = Column(JSON, nullable=True)  # ej: {"sentadilla": 20, "flexion": 10}

    enemigo_id = Column(Integer, ForeignKey("enemigos.id"), nullable=True)
    enemigo = relationship("Enemigo", back_populates="pisos_mazmorra", lazy="raise_on_sql")
