from datetime import date
from sqlalchemy.orm import Session, selectinload
from app.models.mazmorra import Mazmorra, PisoMazmorra


class MazmorraRepository:
    def __init__(self, db: Session):
        self.db = db

    # ── Mazmorras ───────────────────────────────────────────────────
    def get_by_id(self, mazmorra_id: int) -> Mazmorra | None:
        return self.db.query(Mazmorra).filter(Mazmorra.id == mazmorra_id).first()

    def get_diaria(self) -> Mazmorra | None:
        """Retorna la mazmorra disponible para hoy (por fecha_disponible)."""
        today = date.today()
        return (
            self.db.query(Mazmorra)
            .filter(Mazmorra.fecha_disponible == today)
            .first()
        )

    def get_first(self) -> Mazmorra | None:
        """Retorna la primera mazmorra disponible como fallback."""
        return self.db.query(Mazmorra).first()

    def get_all(self, skip: int = 0, limit: int = 100) -> list[Mazmorra]:
        return self.db.query(Mazmorra).offset(skip).limit(limit).all()

    def create(
        self,
        nombre: str,
        fecha_disponible: date | None = None,
        numero_pisos: int = 1,
        dificultad: str = "facil",
    ) -> Mazmorra:
        mazmorra = Mazmorra(
            nombre=nombre,
            fecha_disponible=fecha_disponible,
            numero_pisos=numero_pisos,
            dificultad=dificultad,
        )
        self.db.add(mazmorra)
        self.db.commit()
        self.db.refresh(mazmorra)
        return mazmorra

    def update(self, mazmorra: Mazmorra, **kwargs) -> Mazmorra:
        for key, value in kwargs.items():
            if hasattr(mazmorra, key):
                setattr(mazmorra, key, value)
        self.db.commit()
        self.db.refresh(mazmorra)
        return mazmorra

    def delete(self, mazmorra: Mazmorra) -> None:
        self.db.delete(mazmorra)
        self.db.commit()

    # ── Pisos ────────────────────────────────────────────────────────
    def get_pisos_by_mazmorra(self, mazmorra_id: int) -> list[PisoMazmorra]:
        return (
            self.db.query(PisoMazmorra)
            .options(selectinload(PisoMazmorra.enemigo))
            .filter(PisoMazmorra.mazmorra_id == mazmorra_id)
            .order_by(PisoMazmorra.numero_piso)
            .all()
        )

    def get_piso_by_numero(self, mazmorra_id: int, numero: int) -> PisoMazmorra | None:
        return (
            self.db.query(PisoMazmorra)
            .filter(
                PisoMazmorra.mazmorra_id == mazmorra_id,
                PisoMazmorra.numero_piso == numero,
            )
            .first()
        )

    def crear_piso(
        self,
        mazmorra_id: int,
        numero_piso: int,
        ejercicios_requeridos: dict,
        enemigo_id: int | None = None,
    ) -> PisoMazmorra:
        piso = PisoMazmorra(
            mazmorra_id=mazmorra_id,
            numero_piso=numero_piso,
            ejercicios_requeridos=ejercicios_requeridos,
            enemigo_id=enemigo_id,
        )
        self.db.add(piso)
        self.db.commit()
        self.db.refresh(piso)
        return piso
