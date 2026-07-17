from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.core.database import Base


class Logro(Base):
    __tablename__ = "logros"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nombre = Column(String(100), nullable=False, unique=True)
    descripcion = Column(Text, nullable=True)
    condicion = Column(JSON, nullable=False)  # ej: {"tipo": "flexiones_totales", "cantidad": 100}
    icono_url = Column(String(255), nullable=True)

    # Relaciones
    usuarios_obtenidos = relationship("LogroUsuario", back_populates="logro", lazy="raise_on_sql")


class LogroUsuario(Base):
    __tablename__ = "logro_usuario"

    id = Column(Integer, primary_key=True, autoincrement=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    usuario = relationship("Usuario", back_populates="logros_obtenidos", lazy="raise_on_sql")

    logro_id = Column(Integer, ForeignKey("logros.id"), nullable=False)
    logro = relationship("Logro", back_populates="usuarios_obtenidos", lazy="raise_on_sql")

    fecha_obtenido = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
