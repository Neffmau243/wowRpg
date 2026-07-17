from sqlalchemy.orm import Session

from app.repositories.combate_repository import CombateRepository
from app.repositories.ejercicio_repository import EjercicioRepository
from app.repositories.enemigo_repository import EnemigoRepository
from app.repositories.usuario_repository import UsuarioRepository
from app.models.usuario import Usuario
from app.models.entrenamiento import Entrenamiento
from app.schemas.combate import CombateActivoOut, ResultadoRepeticionOut
from app.core.exceptions import NotFoundError, BadRequestError
from app.services.progreso_service import ProgresoService
from app.services.recompensa_service import RecompensaService
from app.services.combate_calculator import CombateCalculator


class CombateService:
    def __init__(self, db: Session):
        self.combate_repo = CombateRepository(db)
        self.ejercicio_repo = EjercicioRepository(db)
        self.enemigo_repo = EnemigoRepository(db)
        self.usuario_repo = UsuarioRepository(db)
        self.progreso_service = ProgresoService(db)
        self.recompensa_service = RecompensaService(db)

    def get_estado(self, usuario: Usuario) -> CombateActivoOut | None:
        combate = self.combate_repo.get_combate_activo(usuario.id)
        if not combate:
            return None
        return CombateActivoOut.model_validate(combate)

    def iniciar_combate(self, usuario: Usuario, enemigo_id: int) -> CombateActivoOut:
        enemigo = self.enemigo_repo.get_by_id(enemigo_id)
        if not enemigo:
            raise NotFoundError("Enemigo no encontrado")

        combate = self.combate_repo.iniciar_combate(usuario.id, enemigo)
        return CombateActivoOut.model_validate(combate)

    def procesar_repeticion(
        self,
        usuario: Usuario,
        ejercicio_id: int,
        repeticiones: int,
    ) -> ResultadoRepeticionOut:
        ejercicio = self.ejercicio_repo.get_by_id(ejercicio_id)
        if not ejercicio:
            raise NotFoundError("Ejercicio no encontrado")

        combate = self.combate_repo.get_combate_activo(usuario.id)
        if not combate:
            raise BadRequestError("No tienes un combate activo. Inicia uno primero.")

        # ── 1. Calcular efecto (lógica pura sin BD) ──────────────
        dano_total, efecto = CombateCalculator.calcular_efecto(ejercicio, repeticiones, usuario)

        # ── 2. Aplicar efecto (solo orquesta repos) ───────────────
        if efecto == "escudo":
            self.combate_repo.agregar_escudo(combate, dano_total)
        elif efecto == "recuperacion":
            self.combate_repo.aplicar_curacion(usuario, dano_total)
        else:
            escudo_restante, danio_final = CombateCalculator.calcular_escudo_y_danio(
                combate.escudo_activo, dano_total
            )
            self.combate_repo.guardar_reduccion_escudo_y_danio(
                combate, escudo_restante, danio_final
            )

        # ── 3. Verificar derrota y recompensas ────────────────────
        combate_refrescado = self.combate_repo.get_combate_activo(usuario.id)
        enemigo_derrotado = (
            combate_refrescado is None
            or CombateCalculator.verificar_derrota(combate_refrescado.vida_enemigo_actual)
        )

        xp_ganada = 0
        monedas_ganadas = 0

        if enemigo_derrotado and combate:
            enemigo = combate.enemigo
            recompensa = self.recompensa_service.otorgar_recompensa_combate(usuario, enemigo)
            xp_ganada = recompensa["xp_ganada"]
            monedas_ganadas = recompensa["monedas_ganadas"]
            self.combate_repo.finalizar_combate(combate)

        vida_restante = 0
        if combate_refrescado and not enemigo_derrotado:
            vida_restante = combate_refrescado.vida_enemigo_actual

        return ResultadoRepeticionOut(
            dano_infligido=dano_total,
            efecto_aplicado=efecto,
            vida_enemigo_restante=vida_restante,
            enemigo_derrotado=enemigo_derrotado,
            xp_ganada=xp_ganada,
            monedas_ganadas=monedas_ganadas,
        )

    def finalizar_entrenamiento(
        self,
        usuario: Usuario,
        duracion_segundos: int,
    ) -> Entrenamiento:
        """Cierra la sesión de entrenamiento sin combate activo."""
        entrenamiento = self.combate_repo.crear_entrenamiento(
            usuario_id=usuario.id,
            duracion_segundos=duracion_segundos,
        )
        self.progreso_service.actualizar_racha(usuario)
        return entrenamiento
