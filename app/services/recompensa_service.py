from sqlalchemy.orm import Session

from app.repositories.usuario_repository import UsuarioRepository
from app.repositories.item_repository import ItemRepository
from app.models.usuario import Usuario
from app.models.enemigo import Enemigo
from app.models.mision import Mision


class RecompensaService:
    def __init__(self, db: Session):
        self.usuario_repo = UsuarioRepository(db)
        self.item_repo = ItemRepository(db)

    def otorgar_recompensa_combate(self, usuario: Usuario, enemigo: Enemigo) -> dict:
        """Otorga XP y monedas al derrotar un enemigo."""
        xp_base = enemigo.xp_otorgada
        monedas_base = enemigo.monedas_otorgadas
        bono_xp = int(xp_base * 0.1 * max(0, usuario.nivel - 1))

        xp_total = xp_base + bono_xp
        monedas_total = monedas_base

        self.usuario_repo.add_experiencia(usuario, xp_total)
        self.usuario_repo.add_monedas(usuario, monedas_total)

        return {"xp_ganada": xp_total, "monedas_ganadas": monedas_total}

    def otorgar_recompensa_mision(self, usuario: Usuario, mision: Mision) -> dict:
        """Otorga la recompensa de una misión completada."""
        self.usuario_repo.add_experiencia(usuario, mision.recompensa_xp)
        self.usuario_repo.add_monedas(usuario, mision.recompensa_monedas)

        return {"xp_ganada": mision.recompensa_xp, "monedas_ganadas": mision.recompensa_monedas}
