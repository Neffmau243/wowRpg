from sqlalchemy.orm import Session
from app.models.personaje import Personaje


class PersonajeRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, personaje_id: int) -> Personaje | None:
        return self.db.query(Personaje).filter(Personaje.id == personaje_id).first()

    def get_all(self, skip: int = 0, limit: int = 100) -> list[Personaje]:
        return self.db.query(Personaje).offset(skip).limit(limit).all()

    def create(
        self,
        nombre: str,
        descripcion: str | None = None,
        bono_fuerza: int = 0,
        bono_defensa: int = 0,
        bono_velocidad: int = 0,
        sprite_url: str | None = None,
    ) -> Personaje:
        personaje = Personaje(
            nombre=nombre,
            descripcion=descripcion,
            bono_fuerza=bono_fuerza,
            bono_defensa=bono_defensa,
            bono_velocidad=bono_velocidad,
            sprite_url=sprite_url,
        )
        self.db.add(personaje)
        self.db.commit()
        self.db.refresh(personaje)
        return personaje

    def update(self, personaje: Personaje, **kwargs) -> Personaje:
        for key, value in kwargs.items():
            if hasattr(personaje, key):
                setattr(personaje, key, value)
        self.db.commit()
        self.db.refresh(personaje)
        return personaje

    def delete(self, personaje: Personaje) -> None:
        self.db.delete(personaje)
        self.db.commit()
