from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies import get_current_user
from app.services.logro_service import LogroService
from app.schemas.logro import LogroOut, LogroUsuarioOut
from app.models.usuario import Usuario

router = APIRouter(prefix="/logros", tags=["Logros"])


@router.get("", response_model=list[LogroOut])
def get_logros(
    db: Session = Depends(get_db),
):
    service = LogroService(db)
    return service.get_logros()


@router.get("/usuario", response_model=list[LogroUsuarioOut])
def get_logros_usuario(
    usuario: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = LogroService(db)
    return service.get_logros_usuario(usuario)
