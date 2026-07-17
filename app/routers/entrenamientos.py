from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies import get_current_user
from app.schemas.combate import RepeticionCreate, FinalizarEntrenamiento, ResultadoRepeticionOut
from app.schemas.entrenamiento import EntrenamientoOut
from app.services.combate_service import CombateService
from app.models.usuario import Usuario

router = APIRouter(prefix="/entrenamientos", tags=["Entrenamiento y Combate"])


@router.post("/repeticion", response_model=ResultadoRepeticionOut)
def registrar_repeticion(
    data: RepeticionCreate,
    usuario: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Recibe el conteo de repeticiones de un ejercicio (desde el módulo IA
    o manualmente) y procesa el daño/efecto sobre el combate activo.
    """
    service = CombateService(db)
    return service.procesar_repeticion(
        usuario=usuario,
        ejercicio_id=data.ejercicio_id,
        repeticiones=data.repeticiones,
    )


@router.post("/finalizar", response_model=EntrenamientoOut)
def finalizar_entrenamiento(
    data: FinalizarEntrenamiento,
    usuario: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Cierra la sesión de entrenamiento actual."""
    service = CombateService(db)
    entrenamiento = service.finalizar_entrenamiento(
        usuario=usuario,
        duracion_segundos=data.duracion_segundos,
    )
    return EntrenamientoOut.model_validate(entrenamiento)
