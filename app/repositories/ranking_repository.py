from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.usuario import Usuario
from app.models.entrenamiento import Entrenamiento


class RankingRepository:
    def __init__(self, db: Session):
        self.db = db

    def ranking_por_nivel(self, limite: int = 10) -> list[Usuario]:
        return (
            self.db.query(Usuario)
            .order_by(Usuario.nivel.desc(), Usuario.experiencia.desc())
            .limit(limite)
            .all()
        )

    def ranking_por_xp(self, limite: int = 10) -> list[Usuario]:
        return (
            self.db.query(Usuario)
            .order_by(Usuario.experiencia.desc())
            .limit(limite)
            .all()
        )

    def ranking_por_repeticiones(self, limite: int = 10) -> list[tuple]:
        return (
            self.db.query(
                Usuario.nombre_usuario,
                Usuario.nivel,
                func.coalesce(func.sum(Entrenamiento.repeticiones_totales), 0).label("total_repeticiones"),
            )
            .outerjoin(Entrenamiento, Entrenamiento.usuario_id == Usuario.id)
            .group_by(Usuario.id)
            .order_by(func.coalesce(func.sum(Entrenamiento.repeticiones_totales), 0).desc())
            .limit(limite)
            .all()
        )
