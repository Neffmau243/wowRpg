from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies import get_current_user
from app.services.mision_service import MisionService
from app.schemas.mision import MisionActivaOut, MisionProgresoOut, ReclamarRecompensaOut
from app.models.usuario import Usuario

router = APIRouter(prefix="/misiones", tags=["Misiones"])


@router.get("", response_model=list[MisionProgresoOut])
def get_misiones(
    usuario: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = MisionService(db)
    return service.get_misiones_usuario(usuario)


@router.get("/activas", response_model=list[MisionActivaOut])
def get_misiones_activas(
    db: Session = Depends(get_db),
):
    service = MisionService(db)
    return service.get_activas()


@router.post("/{mision_id}/reclamar", response_model=ReclamarRecompensaOut)
def reclamar_recompensa(
    mision_id: int,
    usuario: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = MisionService(db)
    return service.reclamar_recompensa(usuario, mision_id)
