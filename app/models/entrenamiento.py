from datetime import datetime, timezone
from sqlalchemy import Column, Integer, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base


class Entrenamiento(Base):
    __tablename__ = "entrenamientos"

    id = Column(Integer, primary_key=True, autoincrement=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    usuario = relationship("Usuario", back_populates="entrenamientos", lazy="raise_on_sql")

    fecha = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    duracion_segundos = Column(Integer, default=0, nullable=False)
    repeticiones_totales = Column(Integer, default=0, nullable=False)

    xp_ganada = Column(Integer, default=0, nullable=False)
    monedas_ganadas = Column(Integer, default=0, nullable=False)

    # Relaciones
    detalles = relationship(
        "EntrenamientoDetalle",
        back_populates="entrenamiento",
        lazy="raise_on_sql",
        cascade="all, delete-orphan",
    )


class EntrenamientoDetalle(Base):
    __tablename__ = "entrenamiento_detalle"

    id = Column(Integer, primary_key=True, autoincrement=True)
    entrenamiento_id = Column(Integer, ForeignKey("entrenamientos.id"), nullable=False)
    entrenamiento = relationship("Entrenamiento", back_populates="detalles", lazy="raise_on_sql")

    ejercicio_id = Column(Integer, ForeignKey("ejercicios.id"), nullable=False)
    ejercicio = relationship("Ejercicio", back_populates="detalles_entrenamiento", lazy="raise_on_sql")

    repeticiones = Column(Integer, nullable=False)

    @property
    def ejercicio_nombre(self) -> str:
        return self.ejercicio.nombre if self.ejercicio else ""


class CombateActivo(Base):
    __tablename__ = "combate_activo"

    id = Column(Integer, primary_key=True, autoincrement=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), unique=True, nullable=False)
    usuario = relationship("Usuario", back_populates="combate_activo", lazy="raise_on_sql")

    enemigo_id = Column(Integer, ForeignKey("enemigos.id"), nullable=False)
    enemigo = relationship("Enemigo", back_populates="combates_activos", lazy="raise_on_sql")

    vida_enemigo_actual = Column(Integer, nullable=False)
    escudo_activo = Column(Integer, default=0, nullable=False)
    fecha_inicio = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    @property
    def enemigo_nombre(self) -> str:
        return self.enemigo.nombre if self.enemigo else ""

    @property
    def enemigo_vida_maxima(self) -> int:
        return self.enemigo.vida_maxima if self.enemigo else 0
