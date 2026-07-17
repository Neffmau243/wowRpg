from datetime import datetime, timezone
from sqlalchemy import (
    Column, Integer, String, DateTime, Enum as SAEnum, ForeignKey, Text
)
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum


class RolUsuario(str, enum.Enum):
    USUARIO = "usuario"
    ADMIN = "admin"


class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nombre_usuario = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    rol = Column(SAEnum(RolUsuario), default=RolUsuario.USUARIO, nullable=False)

    personaje_id = Column(Integer, ForeignKey("personajes.id"), nullable=True)
    personaje = relationship("Personaje", back_populates="usuarios", lazy="raise_on_sql")

    nivel = Column(Integer, default=1, nullable=False)
    experiencia = Column(Integer, default=0, nullable=False)
    monedas = Column(Integer, default=0, nullable=False)

    vida_actual = Column(Integer, default=100, nullable=False)
    vida_maxima = Column(Integer, default=100, nullable=False)
    energia_actual = Column(Integer, default=100, nullable=False)
    energia_maxima = Column(Integer, default=100, nullable=False)

    fuerza = Column(Integer, default=10, nullable=False)
    defensa = Column(Integer, default=10, nullable=False)
    velocidad = Column(Integer, default=10, nullable=False)

    racha_dias = Column(Integer, default=0, nullable=False)
    fecha_registro = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    ultima_conexion = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    # Relaciones — usando raise_on_sql para evitar N+1: cargar explícitamente con selectinload()
    entrenamientos = relationship("Entrenamiento", back_populates="usuario", lazy="raise_on_sql")
    combate_activo = relationship("CombateActivo", uselist=False, back_populates="usuario", lazy="raise_on_sql")
    inventario = relationship("InventarioUsuario", back_populates="usuario", lazy="raise_on_sql")
    misiones_progreso = relationship("MisionProgresoUsuario", back_populates="usuario", lazy="raise_on_sql")
    logros_obtenidos = relationship("LogroUsuario", back_populates="usuario", lazy="raise_on_sql")
