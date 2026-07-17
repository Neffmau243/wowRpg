from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.core.database import Base


class Mision(Base):
    __tablename__ = "misiones"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nombre = Column(String(100), nullable=False)
    descripcion = Column(Text, nullable=True)
    objetivo = Column(JSON, nullable=False)  # ej: {"sentadilla": 20, "enemigos_derrotados": 5}

    recompensa_xp = Column(Integer, default=0, nullable=False)
    recompensa_monedas = Column(Integer, default=0, nullable=False)

    activa = Column(Boolean, default=True, nullable=False)

    # Relaciones
    progresos = relationship("MisionProgresoUsuario", back_populates="mision", lazy="raise_on_sql")


class MisionProgresoUsuario(Base):
    __tablename__ = "mision_progreso_usuario"

    id = Column(Integer, primary_key=True, autoincrement=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    usuario = relationship("Usuario", back_populates="misiones_progreso", lazy="raise_on_sql")

    mision_id = Column(Integer, ForeignKey("misiones.id"), nullable=False)
    mision = relationship("Mision", back_populates="progresos", lazy="raise_on_sql")

    progreso_actual = Column(JSON, nullable=True)  # ej: {"sentadilla": 10, "enemigos_derrotados": 2}
    completada = Column(Boolean, default=False, nullable=False)
    fecha_completada = Column(DateTime, nullable=True)
