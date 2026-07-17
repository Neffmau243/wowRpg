from datetime import datetime, timezone
from sqlalchemy.orm import Session

from app.repositories.usuario_repository import UsuarioRepository
from app.models.usuario import Usuario


class ProgresoService:
    def __init__(self, db: Session):
        self.usuario_repo = UsuarioRepository(db)

    def actualizar_progreso(
        self, usuario: Usuario, xp: int = 0, monedas: int = 0
    ) -> Usuario:
        """Agrega XP y monedas al usuario, verificando subida de nivel."""
        if xp > 0:
            usuario = self.usuario_repo.add_experiencia(usuario, xp)
        if monedas > 0:
            usuario = self.usuario_repo.add_monedas(usuario, monedas)
        return usuario

    def actualizar_racha(self, usuario: Usuario) -> Usuario:
        """
        Actualiza la racha de días consecutivos de entrenamiento.
        La lógica de fecha y la persistencia están en el repository.
        """
        ahora = datetime.now(timezone.utc)
        return self.usuario_repo.actualizar_racha(usuario, ahora)
