from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies import get_current_user
from app.services.inventario_service import InventarioService
from app.schemas.inventario import InventarioItemOut, EquiparItemOut
from app.models.usuario import Usuario

router = APIRouter(prefix="/inventario", tags=["Inventario y Tienda"])


@router.get("", response_model=list[InventarioItemOut])
def get_inventario(
    usuario: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = InventarioService(db)
    return service.get_inventario(usuario)


@router.post("/equipar/{item_id}", response_model=EquiparItemOut)
def equipar_item(
    item_id: int,
    usuario: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = InventarioService(db)
    return service.equipar_item(usuario, item_id)
