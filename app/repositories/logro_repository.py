from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.models.logro import Logro, LogroUsuario


class LogroRepository:
    def __init__(self, db: Session):
        self.db = db

    # ── Logros ──────────────────────────────────────────────────────
    def get_by_id(self, logro_id: int) -> Logro | None:
        return self.db.query(Logro).filter(Logro.id == logro_id).first()

    def get_all(self, skip: int = 0, limit: int = 100) -> list[Logro]:
        return self.db.query(Logro).offset(skip).limit(limit).all()

    def create(
        self,
        nombre: str,
        descripcion: str | None,
        condicion: dict,
        icono_url: str | None = None,
    ) -> Logro:
        logro = Logro(
            nombre=nombre,
            descripcion=descripcion,
            condicion=condicion,
            icono_url=icono_url,
        )
        self.db.add(logro)
        self.db.commit()
        self.db.refresh(logro)
        return logro

    def update(self, logro: Logro, **kwargs) -> Logro:
        for key, value in kwargs.items():
            if hasattr(logro, key):
                setattr(logro, key, value)
        self.db.commit()
        self.db.refresh(logro)
        return logro

    def delete(self, logro: Logro) -> None:
        self.db.delete(logro)
        self.db.commit()

    # ── Logros de usuario ───────────────────────────────────────────
    def obtener_logros_usuario(self, usuario_id: int) -> list[LogroUsuario]:
        return (
            self.db.query(LogroUsuario)
            .filter(LogroUsuario.usuario_id == usuario_id)
            .all()
        )

    def usuario_tiene_logro(self, usuario_id: int, logro_id: int) -> bool:
        return (
            self.db.query(LogroUsuario)
            .filter(
                LogroUsuario.usuario_id == usuario_id,
                LogroUsuario.logro_id == logro_id,
            )
            .first()
            is not None
        )

    def otorgar_logro(self, usuario_id: int, logro_id: int) -> LogroUsuario:
        logro_usuario = LogroUsuario(
            usuario_id=usuario_id,
            logro_id=logro_id,
            fecha_obtenido=datetime.now(timezone.utc),
        )
        self.db.add(logro_usuario)
        self.db.commit()
        self.db.refresh(logro_usuario)
        return logro_usuario
