from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies import get_current_user
from app.services.mazmorra_service import MazmorraService
from app.schemas.mazmorra import MazmorraDiariaOut, MazmorraDetalleOut, AvancePisoOut
from app.models.usuario import Usuario

router = APIRouter(prefix="/mazmorras", tags=["Mazmorras"])


@router.get("/diaria", response_model=MazmorraDiariaOut)
def get_mazmorra_diaria(
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_current_user),
):
    service = MazmorraService(db)
    return service.get_mazmorra_diaria()


@router.get("/{mazmorra_id}/pisos", response_model=MazmorraDetalleOut)
def get_pisos_mazmorra(
    mazmorra_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_current_user),
):
    service = MazmorraService(db)
    return service.get_pisos(mazmorra_id)


@router.post("/{mazmorra_id}/avanzar", response_model=AvancePisoOut)
def avanzar_piso(
    mazmorra_id: int,
    piso_actual: int = 1,
    usuario: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = MazmorraService(db)
    return service.avanzar_piso(usuario, mazmorra_id, piso_actual)
