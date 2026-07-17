from sqlalchemy.orm import Session

from app.repositories.mazmorra_repository import MazmorraRepository
from app.repositories.enemigo_repository import EnemigoRepository
from app.repositories.combate_repository import CombateRepository
from app.models.usuario import Usuario
from app.schemas.mazmorra import (
    MazmorraDiariaOut, MazmorraDetalleOut, MazmorraResumenOut,
    PisoOut, EnemigoResumenOut, AvancePisoOut,
)
from app.core.exceptions import NotFoundError


class MazmorraService:
    def __init__(self, db: Session):
        self.mazmorra_repo = MazmorraRepository(db)
        self.enemigo_repo = EnemigoRepository(db)
        self.combate_repo = CombateRepository(db)

    def get_mazmorra_diaria(self) -> MazmorraDiariaOut:
        mazmorra = self.mazmorra_repo.get_diaria()
        if not mazmorra:
            # Fallback: si no hay mazmorra asignada para hoy, tomar la primera disponible
            mazmorra = self.mazmorra_repo.get_first()
        if not mazmorra:
            raise NotFoundError("No hay mazmorras disponibles")
        return MazmorraDiariaOut(
            id=mazmorra.id,
            nombre=mazmorra.nombre,
            dificultad=mazmorra.dificultad,
            numero_pisos=mazmorra.numero_pisos,
        )

    def get_pisos(self, mazmorra_id: int) -> MazmorraDetalleOut:
        mazmorra = self.mazmorra_repo.get_by_id(mazmorra_id)
        if not mazmorra:
            raise NotFoundError("Mazmorra no encontrada")

        pisos = self.mazmorra_repo.get_pisos_by_mazmorra(mazmorra_id)
        pisos_out = []
        for piso in pisos:
            enemigo = piso.enemigo
            enemigo_out = None
            if enemigo:
                enemigo_out = EnemigoResumenOut(
                    id=enemigo.id,
                    nombre=enemigo.nombre,
                    vida_maxima=enemigo.vida_maxima,
                    ataque=enemigo.ataque,
                    xp_otorgada=enemigo.xp_otorgada,
                    monedas_otorgadas=enemigo.monedas_otorgadas,
                    es_jefe=enemigo.es_jefe,
                )
            pisos_out.append(PisoOut(
                numero_piso=piso.numero_piso,
                ejercicios_requeridos=piso.ejercicios_requeridos,
                enemigo=enemigo_out,
            ))

        return MazmorraDetalleOut(
            mazmorra=MazmorraResumenOut(
                id=mazmorra.id,
                nombre=mazmorra.nombre,
                dificultad=mazmorra.dificultad,
                numero_pisos=mazmorra.numero_pisos,
            ),
            pisos=pisos_out,
        )

    def avanzar_piso(self, usuario: Usuario, mazmorra_id: int, piso_actual: int) -> AvancePisoOut:
        mazmorra = self.mazmorra_repo.get_by_id(mazmorra_id)
        if not mazmorra:
            raise NotFoundError("Mazmorra no encontrada")

        if piso_actual >= mazmorra.numero_pisos:
            return AvancePisoOut(
                mazmorra_completada=True,
                mensaje=f"¡Has completado la mazmorra '{mazmorra.nombre}'!",
            )

        siguiente_piso = piso_actual + 1
        piso = self.mazmorra_repo.get_piso_by_numero(mazmorra_id, siguiente_piso)
        if not piso:
            raise NotFoundError(f"Piso {siguiente_piso} no encontrado")

        return AvancePisoOut(
            mazmorra_completada=False,
            siguiente_piso={
                "numero": piso.numero_piso,
                "ejercicios_requeridos": piso.ejercicios_requeridos,
            },
            mensaje=f"Avanzando al piso {siguiente_piso}",
        )
