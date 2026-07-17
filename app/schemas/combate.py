from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


# ── Repetición ──────────────────────────────────────────────────────
class RepeticionCreate(BaseModel):
    ejercicio_id: int
    repeticiones: int = Field(..., gt=0, le=1000)


class FinalizarEntrenamiento(BaseModel):
    duracion_segundos: int = Field(..., ge=0)


# ── Combate ─────────────────────────────────────────────────────────
class IniciarCombateRequest(BaseModel):
    enemigo_id: int


class CombateActivoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    enemigo_id: int
    enemigo_nombre: str
    enemigo_vida_maxima: int
    vida_enemigo_actual: int
    escudo_activo: int
    fecha_inicio: datetime


class ResultadoRepeticionOut(BaseModel):
    dano_infligido: int
    efecto_aplicado: str
    vida_enemigo_restante: int
    enemigo_derrotado: bool = False
    xp_ganada: int = 0
    monedas_ganadas: int = 0
