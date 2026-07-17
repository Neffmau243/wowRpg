from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.ranking_service import RankingService
from app.schemas.ranking import RankingEntryOut

router = APIRouter(prefix="/ranking", tags=["Ranking"])


@router.get("", response_model=list[RankingEntryOut])
def get_ranking(
    tipo: str = Query("nivel", description="Criterio: nivel, xp, repeticiones"),
    limite: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    service = RankingService(db)
    return service.get_ranking(tipo=tipo, limite=limite)
