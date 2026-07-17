from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


class EntrenamientoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    fecha: datetime
    duracion_segundos: int
    repeticiones_totales: int
    xp_ganada: int
    monedas_ganadas: int


class EntrenamientoDetalleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ejercicio_id: int
    ejercicio_nombre: str
    repeticiones: int


class EntrenamientoCompletoOut(EntrenamientoOut):
    detalles: list[EntrenamientoDetalleOut] = []
