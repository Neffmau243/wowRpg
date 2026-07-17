from pydantic import BaseModel


class MisionActivaOut(BaseModel):
    id: int
    nombre: str
    descripcion: str | None = None


class MisionProgresoOut(BaseModel):
    id: int
    nombre: str
    descripcion: str | None = None
    objetivo: dict | None = None
    recompensa_xp: int = 0
    recompensa_monedas: int = 0
    progreso_actual: dict | None = None
    completada: bool = False


class ReclamarRecompensaOut(BaseModel):
    mensaje: str
    xp_ganada: int
    monedas_ganadas: int
