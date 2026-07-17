from sqlalchemy.orm import Session

from app.repositories.mision_repository import MisionRepository
from app.repositories.usuario_repository import UsuarioRepository
from app.models.usuario import Usuario
from app.schemas.mision import MisionActivaOut, MisionProgresoOut, ReclamarRecompensaOut
from app.core.exceptions import NotFoundError, BadRequestError
from app.services.recompensa_service import RecompensaService


class MisionService:
    def __init__(self, db: Session):
        self.mision_repo = MisionRepository(db)
        self.usuario_repo = UsuarioRepository(db)
        self.recompensa_service = RecompensaService(db)

    def get_activas(self) -> list[MisionActivaOut]:
        return [
            MisionActivaOut(id=m.id, nombre=m.nombre, descripcion=m.descripcion)
            for m in self.mision_repo.get_activas()
        ]

    def get_misiones_usuario(self, usuario: Usuario) -> list[MisionProgresoOut]:
        misiones = self.mision_repo.get_activas()
        progresos = self.mision_repo.get_misiones_usuario(usuario.id)
        progreso_map = {p.mision_id: p for p in progresos}

        resultado = []
        for mision in misiones:
            progreso = progreso_map.get(mision.id)
            resultado.append(MisionProgresoOut(
                id=mision.id,
                nombre=mision.nombre,
                descripcion=mision.descripcion,
                objetivo=mision.objetivo,
                recompensa_xp=mision.recompensa_xp,
                recompensa_monedas=mision.recompensa_monedas,
                progreso_actual=progreso.progreso_actual if progreso else None,
                completada=progreso.completada if progreso else False,
            ))
        return resultado

    def actualizar_progreso_misiones(
        self, usuario: Usuario, tipo: str, cantidad: int = 1
    ):
        misiones = self.mision_repo.get_activas()
        for mision in misiones:
            objetivo = mision.objetivo or {}
            if tipo in objetivo:
                progreso = self.mision_repo.get_progreso(usuario.id, mision.id)
                progreso_actual = progreso.progreso_actual if progreso else {}

                valor_actual = progreso_actual.get(tipo, 0)
                progreso_actual[tipo] = valor_actual + cantidad

                self.mision_repo.crear_o_actualizar_progreso(
                    usuario.id, mision.id, progreso_actual
                )

                if not (progreso and progreso.completada):
                    if progreso_actual[tipo] >= objetivo[tipo]:
                        prog = self.mision_repo.get_progreso(usuario.id, mision.id)
                        if prog:
                            self.mision_repo.marcar_completada(prog)

    def reclamar_recompensa(self, usuario: Usuario, mision_id: int) -> ReclamarRecompensaOut:
        progreso = self.mision_repo.get_progreso(usuario.id, mision_id)
        if not progreso:
            raise NotFoundError("No tienes progreso en esta misión")

        if not progreso.completada:
            raise BadRequestError("La misión no está completada todavía")

        if progreso.fecha_completada is None:
            raise BadRequestError("Ya reclamaste la recompensa de esta misión")

        mision = progreso.mision
        recompensa = self.recompensa_service.otorgar_recompensa_mision(usuario, mision)
        self.mision_repo.marcar_reclamada(progreso)

        return ReclamarRecompensaOut(
            mensaje=f"Misión '{mision.nombre}' completada",
            xp_ganada=recompensa["xp_ganada"],
            monedas_ganadas=recompensa["monedas_ganadas"],
        )
