from sqlalchemy import Column, Integer, String, Text
from sqlalchemy.orm import relationship
from app.core.database import Base


class Personaje(Base):
    __tablename__ = "personajes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nombre = Column(String(50), nullable=False, unique=True)
    descripcion = Column(Text, nullable=True)

    bono_fuerza = Column(Integer, default=0, nullable=False)
    bono_defensa = Column(Integer, default=0, nullable=False)
    bono_velocidad = Column(Integer, default=0, nullable=False)

    sprite_url = Column(String(255), nullable=True)

    # Relaciones
    usuarios = relationship("Usuario", back_populates="personaje", lazy="raise_on_sql")
