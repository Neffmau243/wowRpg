from datetime import datetime
from pydantic import BaseModel


class LogroOut(BaseModel):
    id: int
    nombre: str
    descripcion: str | None = None
    condicion: dict | None = None
    icono_url: str | None = None


class LogroUsuarioOut(LogroOut):
    obtenido: bool = False
    fecha_obtenido: datetime | None = None
