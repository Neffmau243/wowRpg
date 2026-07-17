from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies import get_current_user
from app.schemas.usuario import UsuarioUpdate, UsuarioPerfilOut, UsuarioOut, EstadisticasOut
from app.schemas.entrenamiento import EntrenamientoCompletoOut
from app.services.usuario_service import UsuarioService
from app.models.usuario import Usuario

router = APIRouter(prefix="/usuarios", tags=["Usuarios"])


@router.get("/perfil", response_model=UsuarioPerfilOut)
def get_perfil(
    usuario: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = UsuarioService(db)
    return service.get_perfil(usuario)


@router.put("/perfil", response_model=UsuarioOut)
def update_perfil(
    data: UsuarioUpdate,
    usuario: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = UsuarioService(db)
    return service.update_perfil(usuario, data.model_dump(exclude_unset=True))


@router.put("/personaje", response_model=UsuarioOut)
def seleccionar_personaje(
    personaje_id: int,
    usuario: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = UsuarioService(db)
    return service.seleccionar_personaje(usuario, personaje_id)


@router.get("/estadisticas", response_model=EstadisticasOut)
def get_estadisticas(
    usuario: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = UsuarioService(db)
    return service.get_estadisticas(usuario)


@router.get("/historial", response_model=list[EntrenamientoCompletoOut])
def get_historial(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    usuario: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = UsuarioService(db)
    return service.get_historial(usuario, skip=skip, limit=limit)
