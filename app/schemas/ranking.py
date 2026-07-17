from pydantic import BaseModel


class RankingEntryOut(BaseModel):
    posicion: int
    nombre_usuario: str
    nivel: int = 0
    experiencia: int = 0
    total_repeticiones: int | None = None
