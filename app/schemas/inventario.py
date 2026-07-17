from pydantic import BaseModel, Field


class InventarioItemOut(BaseModel):
    id: int
    item_id: int
    nombre: str
    tipo: str
    rareza: str
    bono_fuerza: int = 0
    bono_defensa: int = 0
    bono_velocidad: int = 0
    cantidad: int = 1
    equipado: bool = False


class TiendaItemOut(BaseModel):
    id: int
    nombre: str
    tipo: str
    rareza: str
    bono_fuerza: int = 0
    bono_defensa: int = 0
    bono_velocidad: int = 0
    precio_monedas: int = 0


class EquiparItemOut(BaseModel):
    mensaje: str
    equipado: bool = True


class ComprarItemOut(BaseModel):
    mensaje: str
    monedas_restantes: int
