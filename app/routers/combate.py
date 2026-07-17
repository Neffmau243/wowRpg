from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies import get_current_user
from app.schemas.combate import IniciarCombateRequest, CombateActivoOut
from app.services.combate_service import CombateService
from app.models.usuario import Usuario

router = APIRouter(prefix="/combate", tags=["Entrenamiento y Combate"])


@router.get("/estado", response_model=CombateActivoOut | None)
def get_estado_combate(
    usuario: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retorna el combate activo del usuario, si tiene uno."""
    service = CombateService(db)
    return service.get_estado(usuario)


@router.post("/iniciar", response_model=CombateActivoOut, status_code=201)
def iniciar_combate(
    data: IniciarCombateRequest,
    usuario: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Asigna un enemigo activo al usuario para comenzar un combate."""
    service = CombateService(db)
    return service.iniciar_combate(usuario, enemigo_id=data.enemigo_id)
