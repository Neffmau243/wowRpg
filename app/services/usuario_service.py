from sqlalchemy.orm import Session

from app.repositories.usuario_repository import UsuarioRepository
from app.repositories.personaje_repository import PersonajeRepository
from app.repositories.combate_repository import CombateRepository
from app.models.usuario import Usuario
from app.schemas.usuario import UsuarioPerfilOut, EstadisticasOut, UsuarioOut
from app.schemas.entrenamiento import EntrenamientoCompletoOut
from app.core.exceptions import NotFoundError


class UsuarioService:
    def __init__(self, db: Session):
        self.usuario_repo = UsuarioRepository(db)
        self.personaje_repo = PersonajeRepository(db)
        self.combate_repo = CombateRepository(db)

    def get_perfil(self, usuario: Usuario) -> UsuarioPerfilOut:
        usuario_completo = self.usuario_repo.get_by_id_with_relations(
            usuario.id, load_personaje=True
        )
        perfil = UsuarioPerfilOut.model_validate(usuario_completo or usuario)
        if usuario_completo and usuario_completo.personaje:
            perfil.personaje_nombre = usuario_completo.personaje.nombre
        return perfil

    def update_perfil(self, usuario: Usuario, data: dict) -> UsuarioOut:
        usuario_actualizado = self.usuario_repo.update(usuario, **data)
        return UsuarioOut.model_validate(usuario_actualizado)

    def seleccionar_personaje(self, usuario: Usuario, personaje_id: int) -> UsuarioOut:
        personaje = self.personaje_repo.get_by_id(personaje_id)
        if not personaje:
            raise NotFoundError("Personaje no encontrado")

        usuario_actualizado = self.usuario_repo.update(
            usuario,
            personaje_id=personaje.id,
            fuerza=usuario.fuerza + personaje.bono_fuerza,
            defensa=usuario.defensa + personaje.bono_defensa,
            velocidad=usuario.velocidad + personaje.bono_velocidad,
        )
        return UsuarioOut.model_validate(usuario_actualizado)

    def get_estadisticas(self, usuario: Usuario) -> EstadisticasOut:
        historial = self.combate_repo.get_historial_entrenamientos(usuario.id, limit=1000)
        total_entrenamientos = len(historial)
        total_repeticiones = sum(e.repeticiones_totales for e in historial)
        total_xp = sum(e.xp_ganada for e in historial)
        total_monedas = sum(e.monedas_ganadas for e in historial)

        usuario_completo = self.usuario_repo.get_by_id_with_relations(
            usuario.id, load_misiones=True, load_logros=True
        )
        misiones_progreso = usuario_completo.misiones_progreso if usuario_completo else []
        logros_obtenidos = usuario_completo.logros_obtenidos if usuario_completo else []

        misiones_completadas = sum(
            1 for m in misiones_progreso if m.completada
        )

        return EstadisticasOut(
            total_entrenamientos=total_entrenamientos,
            total_repeticiones=total_repeticiones,
            total_xp_ganada=total_xp,
            total_monedas_ganadas=total_monedas,
            enemigos_derrotados=0,
            misiones_completadas=misiones_completadas,
            logros_obtenidos=len(logros_obtenidos),
            racha_dias=usuario.racha_dias,
        )

    def get_historial(self, usuario: Usuario, skip: int = 0, limit: int = 20) -> list:
        entrenamientos = self.combate_repo.get_historial_entrenamientos(
            usuario.id, skip=skip, limit=limit
        )
        return [EntrenamientoCompletoOut.model_validate(e) for e in entrenamientos]
