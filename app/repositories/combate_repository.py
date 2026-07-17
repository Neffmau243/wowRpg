from datetime import datetime, timezone
from sqlalchemy.orm import Session, selectinload
from app.models.entrenamiento import CombateActivo, Entrenamiento, EntrenamientoDetalle
from app.models.ejercicio import Ejercicio
from app.models.enemigo import Enemigo
from app.models.usuario import Usuario


class CombateRepository:
    def __init__(self, db: Session):
        self.db = db

    # ── Combate activo ──────────────────────────────────────────────
    def get_combate_activo(self, usuario_id: int) -> CombateActivo | None:
        return (
            self.db.query(CombateActivo)
            .options(selectinload(CombateActivo.enemigo))
            .filter(CombateActivo.usuario_id == usuario_id)
            .first()
        )

    def iniciar_combate(self, usuario_id: int, enemigo: Enemigo) -> CombateActivo:
        # Si ya tiene un combate activo, lo reemplaza
        combate_existente = self.get_combate_activo(usuario_id)
        if combate_existente:
            self.db.delete(combate_existente)
            self.db.flush()

        combate = CombateActivo(
            usuario_id=usuario_id,
            enemigo_id=enemigo.id,
            vida_enemigo_actual=enemigo.vida_maxima,
            fecha_inicio=datetime.now(timezone.utc),
        )
        self.db.add(combate)
        self.db.commit()
        self.db.refresh(combate)
        return combate

    def actualizar_vida_enemigo(self, combate: CombateActivo, dano: int) -> CombateActivo:
        combate.vida_enemigo_actual = max(0, combate.vida_enemigo_actual - dano)
        self.db.commit()
        self.db.refresh(combate)
        return combate

    def finalizar_combate(self, combate: CombateActivo) -> None:
        self.db.delete(combate)
        self.db.commit()

    def agregar_escudo(self, combate: CombateActivo, cantidad: int) -> CombateActivo:
        """Agrega escudo al combate activo."""
        combate.escudo_activo += cantidad
        self.db.commit()
        self.db.refresh(combate)
        return combate

    def reducir_escudo(self, combate: CombateActivo, cantidad: int) -> CombateActivo:
        """Reduce el escudo activo del combate."""
        combate.escudo_activo = max(0, combate.escudo_activo - cantidad)
        self.db.commit()
        self.db.refresh(combate)
        return combate

    def aplicar_curacion(self, usuario: Usuario, cantidad: int) -> Usuario:
        """Cura al usuario sin superar su vida máxima."""
        usuario.vida_actual = min(usuario.vida_maxima, usuario.vida_actual + cantidad)
        self.db.commit()
        self.db.refresh(usuario)
        return usuario

    def guardar_reduccion_escudo_y_danio(
        self, combate: CombateActivo, escudo_restante: int, danio_restante: int
    ) -> CombateActivo:
        """
        Aplica la reducción de escudo y el daño restante al enemigo.
        El service ya calculó los valores; esto solo persiste.
        """
        combate.escudo_activo = escudo_restante
        combate.vida_enemigo_actual = max(0, combate.vida_enemigo_actual - danio_restante)
        self.db.commit()
        self.db.refresh(combate)
        return combate

    # ── Entrenamiento ────────────────────────────────────────────────
    def crear_entrenamiento(
        self,
        usuario_id: int,
        duracion_segundos: int = 0,
        repeticiones_totales: int = 0,
        xp_ganada: int = 0,
        monedas_ganadas: int = 0,
    ) -> Entrenamiento:
        entrenamiento = Entrenamiento(
            usuario_id=usuario_id,
            duracion_segundos=duracion_segundos,
            repeticiones_totales=repeticiones_totales,
            xp_ganada=xp_ganada,
            monedas_ganadas=monedas_ganadas,
        )
        self.db.add(entrenamiento)
        self.db.commit()
        self.db.refresh(entrenamiento)
        return entrenamiento

    def agregar_detalle(
        self,
        entrenamiento: Entrenamiento,
        ejercicio_id: int,
        repeticiones: int,
    ) -> EntrenamientoDetalle:
        detalle = EntrenamientoDetalle(
            entrenamiento_id=entrenamiento.id,
            ejercicio_id=ejercicio_id,
            repeticiones=repeticiones,
        )
        self.db.add(detalle)
        self.db.commit()
        self.db.refresh(detalle)
        return detalle

    def get_historial_entrenamientos(
        self, usuario_id: int, skip: int = 0, limit: int = 20
    ) -> list[Entrenamiento]:
        return (
            self.db.query(Entrenamiento)
            .options(
                selectinload(Entrenamiento.detalles).selectinload(EntrenamientoDetalle.ejercicio)
            )
            .filter(Entrenamiento.usuario_id == usuario_id)
            .order_by(Entrenamiento.fecha.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )
