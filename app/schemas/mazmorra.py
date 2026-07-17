from pydantic import BaseModel


class MazmorraResumenOut(BaseModel):
    id: int
    nombre: str
    dificultad: str
    numero_pisos: int


class EnemigoResumenOut(BaseModel):
    id: int
    nombre: str
    vida_maxima: int
    ataque: int
    xp_otorgada: int
    monedas_otorgadas: int
    es_jefe: bool = False


class PisoOut(BaseModel):
    numero_piso: int
    ejercicios_requeridos: dict | None = None
    enemigo: EnemigoResumenOut | None = None


class MazmorraDetalleOut(BaseModel):
    mazmorra: MazmorraResumenOut
    pisos: list[PisoOut]


class AvancePisoOut(BaseModel):
    mazmorra_completada: bool
    siguiente_piso: dict | None = None
    mensaje: str


class MazmorraDiariaOut(BaseModel):
    id: int
    nombre: str
    dificultad: str
    numero_pisos: int
