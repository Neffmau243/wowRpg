from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies import get_current_user
from app.services.inventario_service import InventarioService
from app.schemas.inventario import TiendaItemOut, ComprarItemOut
from app.models.usuario import Usuario

router = APIRouter(prefix="/tienda", tags=["Inventario y Tienda"])


@router.get("", response_model=list[TiendaItemOut])
def get_tienda(
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_current_user),
):
    service = InventarioService(db)
    return service.get_tienda()


@router.post("/comprar/{item_id}", response_model=ComprarItemOut)
def comprar_item(
    item_id: int,
    usuario: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = InventarioService(db)
    return service.comprar_item(usuario, item_id)
