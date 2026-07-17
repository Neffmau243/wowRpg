from sqlalchemy.orm import Session
from app.models.enemigo import Enemigo


class EnemigoRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, enemigo_id: int) -> Enemigo | None:
        return self.db.query(Enemigo).filter(Enemigo.id == enemigo_id).first()

    def get_by_mazmorra(self, mazmorra_id: int) -> list[Enemigo]:
        return self.db.query(Enemigo).filter(Enemigo.mazmorra_id == mazmorra_id).all()

    def get_all(self, skip: int = 0, limit: int = 100) -> list[Enemigo]:
        return self.db.query(Enemigo).offset(skip).limit(limit).all()

    def create(
        self,
        nombre: str,
        vida_maxima: int,
        ataque: int,
        defensa: int,
        xp_otorgada: int = 10,
        monedas_otorgadas: int = 5,
        es_jefe: bool = False,
        sprite_url: str | None = None,
    ) -> Enemigo:
        enemigo = Enemigo(
            nombre=nombre,
            vida_maxima=vida_maxima,
            ataque=ataque,
            defensa=defensa,
            xp_otorgada=xp_otorgada,
            monedas_otorgadas=monedas_otorgadas,
            es_jefe=es_jefe,
            sprite_url=sprite_url,
        )
        self.db.add(enemigo)
        self.db.commit()
        self.db.refresh(enemigo)
        return enemigo

    def update(self, enemigo: Enemigo, **kwargs) -> Enemigo:
        for key, value in kwargs.items():
            if hasattr(enemigo, key):
                setattr(enemigo, key, value)
        self.db.commit()
        self.db.refresh(enemigo)
        return enemigo

    def delete(self, enemigo: Enemigo) -> None:
        self.db.delete(enemigo)
        self.db.commit()
