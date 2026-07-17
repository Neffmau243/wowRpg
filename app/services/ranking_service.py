from sqlalchemy.orm import Session

from app.repositories.ranking_repository import RankingRepository
from app.schemas.ranking import RankingEntryOut


class RankingService:
    def __init__(self, db: Session):
        self.ranking_repo = RankingRepository(db)

    def get_ranking(self, tipo: str = "nivel", limite: int = 10) -> list[RankingEntryOut]:
        match tipo:
            case "nivel":
                usuarios = self.ranking_repo.ranking_por_nivel(limite)
                return [
                    RankingEntryOut(posicion=i, nombre_usuario=u.nombre_usuario, nivel=u.nivel, experiencia=u.experiencia)
                    for i, u in enumerate(usuarios, 1)
                ]
            case "xp":
                usuarios = self.ranking_repo.ranking_por_xp(limite)
                return [
                    RankingEntryOut(posicion=i, nombre_usuario=u.nombre_usuario, nivel=u.nivel, experiencia=u.experiencia)
                    for i, u in enumerate(usuarios, 1)
                ]
            case "repeticiones":
                resultados = self.ranking_repo.ranking_por_repeticiones(limite)
                return [
                    RankingEntryOut(posicion=i, nombre_usuario=nombre, nivel=nivel, total_repeticiones=repeticiones)
                    for i, (nombre, nivel, repeticiones) in enumerate(resultados, 1)
                ]
            case _:
                return []
