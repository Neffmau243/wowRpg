from datetime import datetime
from pydantic import BaseModel, EmailStr, Field, ConfigDict


# ── Base ────────────────────────────────────────────────────────────
class UsuarioBase(BaseModel):
    nombre_usuario: str = Field(..., min_length=3, max_length=50)
    email: EmailStr


class UsuarioCreate(UsuarioBase):
    password: str = Field(..., min_length=6, max_length=128)


class UsuarioUpdate(BaseModel):
    nombre_usuario: str | None = Field(None, min_length=3, max_length=50)
    email: EmailStr | None = None
    password: str | None = Field(None, min_length=6, max_length=128)


# ── Out (respuesta) ─────────────────────────────────────────────────
class UsuarioOut(UsuarioBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    rol: str
    personaje_id: int | None = None
    nivel: int
    experiencia: int
    monedas: int
    vida_actual: int
    vida_maxima: int
    energia_actual: int
    energia_maxima: int
    fuerza: int
    defensa: int
    velocidad: int
    racha_dias: int
    fecha_registro: datetime
    ultima_conexion: datetime


class UsuarioPerfilOut(UsuarioOut):
    """Perfil extendido con información del personaje."""
    personaje_nombre: str | None = None


class MeOut(BaseModel):
    """Respuesta para GET /auth/me"""
    id: int
    nombre_usuario: str
    email: str
    rol: str


class EstadisticasOut(BaseModel):
    total_entrenamientos: int = 0
    total_repeticiones: int = 0
    total_xp_ganada: int = 0
    total_monedas_ganadas: int = 0
    enemigos_derrotados: int = 0
    misiones_completadas: int = 0
    logros_obtenidos: int = 0
    racha_dias: int = 0
