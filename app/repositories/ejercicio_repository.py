from sqlalchemy.orm import Session
from app.models.ejercicio import Ejercicio


class EjercicioRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, ejercicio_id: int) -> Ejercicio | None:
        return self.db.query(Ejercicio).filter(Ejercicio.id == ejercicio_id).first()

    def get_by_nombre(self, nombre: str) -> Ejercicio | None:
        return self.db.query(Ejercicio).filter(Ejercicio.nombre == nombre).first()

    def get_all(self, skip: int = 0, limit: int = 100) -> list[Ejercicio]:
        return self.db.query(Ejercicio).offset(skip).limit(limit).all()

    def create(
        self,
        nombre: str,
        tipo_efecto: str,
        valor_base: int = 10,
        descripcion: str | None = None,
    ) -> Ejercicio:
        ejercicio = Ejercicio(
            nombre=nombre,
            tipo_efecto=tipo_efecto,
            valor_base=valor_base,
            descripcion=descripcion,
        )
        self.db.add(ejercicio)
        self.db.commit()
        self.db.refresh(ejercicio)
        return ejercicio

    def update(self, ejercicio: Ejercicio, **kwargs) -> Ejercicio:
        for key, value in kwargs.items():
            if hasattr(ejercicio, key):
                setattr(ejercicio, key, value)
        self.db.commit()
        self.db.refresh(ejercicio)
        return ejercicio

    def delete(self, ejercicio: Ejercicio) -> None:
        self.db.delete(ejercicio)
        self.db.commit()
