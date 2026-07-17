from sqlalchemy.orm import Session

from app.repositories.logro_repository import LogroRepository
from app.models.usuario import Usuario
from app.models.logro import Logro
from app.schemas.logro import LogroOut, LogroUsuarioOut


class LogroService:
    def __init__(self, db: Session):
        self.logro_repo = LogroRepository(db)

    def get_logros(self) -> list[LogroOut]:
        return [
            LogroOut(
                id=l.id,
                nombre=l.nombre,
                descripcion=l.descripcion,
                condicion=l.condicion,
                icono_url=l.icono_url,
            )
            for l in self.logro_repo.get_all()
        ]

    def get_logros_usuario(self, usuario: Usuario) -> list[LogroUsuarioOut]:
        logros = self.logro_repo.get_all()
        obtenidos = self.logro_repo.obtener_logros_usuario(usuario.id)
        ids_obtenidos = {lo.logro_id for lo in obtenidos}

        resultado = []
        for logro in logros:
            fecha = next(
                (lo.fecha_obtenido for lo in obtenidos if lo.logro_id == logro.id),
                None,
            )
            resultado.append(LogroUsuarioOut(
                id=logro.id,
                nombre=logro.nombre,
                descripcion=logro.descripcion,
                condicion=logro.condicion,
                icono_url=logro.icono_url,
                obtenido=logro.id in ids_obtenidos,
                fecha_obtenido=fecha,
            ))
        return resultado

    def verificar_logros(
        self, usuario: Usuario, tipo: str, cantidad_actual: int
    ) -> list[Logro]:
        logros_nuevos = []
        logros = self.logro_repo.get_all()

        for logro in logros:
            condicion = logro.condicion or {}
            if condicion.get("tipo") != tipo:
                continue
            if self.logro_repo.usuario_tiene_logro(usuario.id, logro.id):
                continue
            if cantidad_actual >= condicion.get("cantidad", 0):
                self.logro_repo.otorgar_logro(usuario.id, logro.id)
                logros_nuevos.append(logro)

        return logros_nuevos
