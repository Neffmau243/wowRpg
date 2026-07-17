from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.core.database import Base


class Enemigo(Base):
    __tablename__ = "enemigos"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nombre = Column(String(50), nullable=False)
    vida_maxima = Column(Integer, nullable=False)
    ataque = Column(Integer, nullable=False)
    defensa = Column(Integer, nullable=False)

    xp_otorgada = Column(Integer, default=10, nullable=False)
    monedas_otorgadas = Column(Integer, default=5, nullable=False)

    mazmorra_id = Column(Integer, ForeignKey("mazmorras.id"), nullable=True)
    mazmorra = relationship("Mazmorra", back_populates="enemigos", lazy="raise_on_sql")

    es_jefe = Column(Boolean, default=False, nullable=False)
    sprite_url = Column(String(255), nullable=True)

    # Relaciones
    pisos_mazmorra = relationship("PisoMazmorra", back_populates="enemigo", lazy="raise_on_sql")
    combates_activos = relationship("CombateActivo", back_populates="enemigo", lazy="raise_on_sql")
