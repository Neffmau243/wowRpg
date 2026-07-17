from typing import Any
from sqlalchemy.orm import Session, selectinload
from app.models.mision import Mision, MisionProgresoUsuario


class MisionRepository:
    def __init__(self, db: Session):
        self.db = db

    # ── Misiones ────────────────────────────────────────────────────
    def get_by_id(self, mision_id: int) -> Mision | None:
        return self.db.query(Mision).filter(Mision.id == mision_id).first()

    def get_activas(self) -> list[Mision]:
        return self.db.query(Mision).filter(Mision.activa.is_(True)).all()

    def get_all(self, skip: int = 0, limit: int = 100) -> list[Mision]:
        return self.db.query(Mision).offset(skip).limit(limit).all()

    def create(
        self,
        nombre: str,
        descripcion: str | None,
        objetivo: dict[str, Any],
        recompensa_xp: int = 0,
        recompensa_monedas: int = 0,
    ) -> Mision:
        mision = Mision(
            nombre=nombre,
            descripcion=descripcion,
            objetivo=objetivo,
            recompensa_xp=recompensa_xp,
            recompensa_monedas=recompensa_monedas,
        )
        self.db.add(mision)
        self.db.commit()
        self.db.refresh(mision)
        return mision

    def update(self, mision: Mision, **kwargs) -> Mision:
        for key, value in kwargs.items():
            if hasattr(mision, key):
                setattr(mision, key, value)
        self.db.commit()
        self.db.refresh(mision)
        return mision

    def delete(self, mision: Mision) -> None:
        self.db.delete(mision)
        self.db.commit()

    # ── Progreso de usuario ─────────────────────────────────────────
    def get_progreso(self, usuario_id: int, mision_id: int) -> MisionProgresoUsuario | None:
        return (
            self.db.query(MisionProgresoUsuario)
            .options(selectinload(MisionProgresoUsuario.mision))
            .filter(
                MisionProgresoUsuario.usuario_id == usuario_id,
                MisionProgresoUsuario.mision_id == mision_id,
            )
            .first()
        )

    def get_misiones_usuario(self, usuario_id: int) -> list[MisionProgresoUsuario]:
        return (
            self.db.query(MisionProgresoUsuario)
            .filter(MisionProgresoUsuario.usuario_id == usuario_id)
            .all()
        )

    def crear_o_actualizar_progreso(
        self, usuario_id: int, mision_id: int, progreso: dict[str, Any]
    ) -> MisionProgresoUsuario:
        prog = self.get_progreso(usuario_id, mision_id)
        if not prog:
            prog = MisionProgresoUsuario(
                usuario_id=usuario_id,
                mision_id=mision_id,
                progreso_actual=progreso,
            )
            self.db.add(prog)
        else:
            prog.progreso_actual = progreso
        self.db.commit()
        self.db.refresh(prog)
        return prog

    def marcar_completada(self, progreso: MisionProgresoUsuario) -> MisionProgresoUsuario:
        from datetime import datetime, timezone

        progreso.completada = True
        progreso.fecha_completada = datetime.now(timezone.utc)
        self.db.commit()
        self.db.refresh(progreso)
        return progreso

    def marcar_reclamada(self, progreso: MisionProgresoUsuario) -> MisionProgresoUsuario:
        """Marca la misión como reclamada seteando fecha_completada a None."""
        progreso.fecha_completada = None
        self.db.commit()
        self.db.refresh(progreso)
        return progreso
