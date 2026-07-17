from sqlalchemy.orm import Session

from app.repositories.usuario_repository import UsuarioRepository
from app.repositories.ejercicio_repository import EjercicioRepository
from app.repositories.enemigo_repository import EnemigoRepository
from app.repositories.personaje_repository import PersonajeRepository
from app.repositories.item_repository import ItemRepository
from app.repositories.mazmorra_repository import MazmorraRepository
from app.repositories.mision_repository import MisionRepository
from app.repositories.logro_repository import LogroRepository
from app.schemas.usuario import UsuarioOut
from app.core.exceptions import NotFoundError


class AdminService:
    def __init__(self, db: Session):
        self.usuario_repo = UsuarioRepository(db)
        self.ejercicio_repo = EjercicioRepository(db)
        self.enemigo_repo = EnemigoRepository(db)
        self.personaje_repo = PersonajeRepository(db)
        self.item_repo = ItemRepository(db)
        self.mazmorra_repo = MazmorraRepository(db)
        self.mision_repo = MisionRepository(db)
        self.logro_repo = LogroRepository(db)

    # ── Helpers genéricos ───────────────────────────────────────────
    def _delete_entity(
        self, repo, entity_id: int, display_name: str,
        name_attr: str = "nombre", gender: str = "o",
    ) -> dict:
        """Busca, elimina y responde con mensaje para cualquier entidad.

        Args:
            repo: Repositorio con métodos get_by_id y delete.
            entity_id: ID de la entidad a eliminar.
            display_name: Nombre para mostrar (ej: \"Ejercicio\", \"Usuario\").
            name_attr: Atributo del nombre (\"nombre\" o \"nombre_usuario\").
            gender: \"o\" para masculino, \"a\" para femenino.
        """
        sufijo = "a" if gender == "a" else "o"
        obj = repo.get_by_id(entity_id)
        if not obj:
            raise NotFoundError(f"{display_name} no encontrad{sufijo}")
        repo.delete(obj)
        entity_name = getattr(obj, name_attr, "")
        return {
            "mensaje": f"{display_name} '{entity_name}' eliminad{sufijo} exitosamente",
            "id": entity_id,
        }

    # ── Usuarios ────────────────────────────────────────────────────
    def list_usuarios(self, skip: int = 0, limit: int = 100) -> list:
        return [UsuarioOut.model_validate(u) for u in self.usuario_repo.get_all(skip=skip, limit=limit)]

    def delete_usuario(self, usuario_id: int) -> dict:
        return self._delete_entity(self.usuario_repo, usuario_id, "Usuario", name_attr="nombre_usuario")

    # ── Ejercicios ──────────────────────────────────────────────────
    def list_ejercicios(self) -> list[dict]:
        return [
            {"id": e.id, "nombre": e.nombre, "tipo_efecto": e.tipo_efecto.value, "valor_base": e.valor_base}
            for e in self.ejercicio_repo.get_all()
        ]

    def create_ejercicio(self, nombre: str, tipo_efecto: str, valor_base: int = 10, descripcion: str | None = None) -> dict:
        e = self.ejercicio_repo.create(nombre=nombre, tipo_efecto=tipo_efecto, valor_base=valor_base, descripcion=descripcion)
        return {"id": e.id, "nombre": e.nombre}

    def update_ejercicio(self, ejercicio_id: int, **kwargs) -> dict:
        ejercicio = self.ejercicio_repo.get_by_id(ejercicio_id)
        if not ejercicio:
            raise NotFoundError("Ejercicio no encontrado")
        self.ejercicio_repo.update(ejercicio, **{k: v for k, v in kwargs.items() if v is not None})
        return {"id": ejercicio.id, "nombre": ejercicio.nombre}

    def delete_ejercicio(self, ejercicio_id: int) -> dict:
        return self._delete_entity(self.ejercicio_repo, ejercicio_id, "Ejercicio")

    # ── Enemigos ────────────────────────────────────────────────────
    def list_enemigos(self) -> list[dict]:
        return [{"id": e.id, "nombre": e.nombre, "vida_maxima": e.vida_maxima} for e in self.enemigo_repo.get_all()]

    def create_enemigo(self, **data) -> dict:
        e = self.enemigo_repo.create(**data)
        return {"id": e.id, "nombre": e.nombre}

    def update_enemigo(self, enemigo_id: int, **kwargs) -> dict:
        enemigo = self.enemigo_repo.get_by_id(enemigo_id)
        if not enemigo:
            raise NotFoundError("Enemigo no encontrado")
        self.enemigo_repo.update(enemigo, **{k: v for k, v in kwargs.items() if v is not None})
        return {"id": enemigo.id, "nombre": enemigo.nombre}

    def delete_enemigo(self, enemigo_id: int) -> dict:
        return self._delete_entity(self.enemigo_repo, enemigo_id, "Enemigo")

    # ── Personajes ──────────────────────────────────────────────────
    def list_personajes(self) -> list[dict]:
        return [{"id": p.id, "nombre": p.nombre} for p in self.personaje_repo.get_all()]

    def create_personaje(self, **data) -> dict:
        p = self.personaje_repo.create(**data)
        return {"id": p.id, "nombre": p.nombre}

    def delete_personaje(self, personaje_id: int) -> dict:
        return self._delete_entity(self.personaje_repo, personaje_id, "Personaje")

    # ── Items ───────────────────────────────────────────────────────
    def list_items(self) -> list[dict]:
        return [{"id": i.id, "nombre": i.nombre, "tipo": i.tipo, "precio": i.precio_monedas} for i in self.item_repo.get_all()]

    def create_item(self, **data) -> dict:
        item = self.item_repo.create(**data)
        return {"id": item.id, "nombre": item.nombre}

    def delete_item(self, item_id: int) -> dict:
        return self._delete_entity(self.item_repo, item_id, "Item")

    # ── Mazmorras ───────────────────────────────────────────────────
    def list_mazmorras(self) -> list[dict]:
        return [{"id": m.id, "nombre": m.nombre, "dificultad": m.dificultad} for m in self.mazmorra_repo.get_all()]

    def create_mazmorra(self, **data) -> dict:
        m = self.mazmorra_repo.create(**data)
        return {"id": m.id, "nombre": m.nombre}

    def delete_mazmorra(self, mazmorra_id: int) -> dict:
        return self._delete_entity(self.mazmorra_repo, mazmorra_id, "Mazmorra", gender="a")

    # ── Misiones ────────────────────────────────────────────────────
    def list_misiones(self) -> list[dict]:
        return [{"id": m.id, "nombre": m.nombre, "activa": m.activa} for m in self.mision_repo.get_all()]

    def create_mision(self, **data) -> dict:
        m = self.mision_repo.create(**data)
        return {"id": m.id, "nombre": m.nombre}

    def delete_mision(self, mision_id: int) -> dict:
        return self._delete_entity(self.mision_repo, mision_id, "Misión", gender="a")

    # ── Logros ──────────────────────────────────────────────────────
    def list_logros(self) -> list[dict]:
        return [{"id": l.id, "nombre": l.nombre} for l in self.logro_repo.get_all()]

    def create_logro(self, **data) -> dict:
        l = self.logro_repo.create(**data)
        return {"id": l.id, "nombre": l.nombre}

    def delete_logro(self, logro_id: int) -> dict:
        return self._delete_entity(self.logro_repo, logro_id, "Logro")

    # ── Reportes ────────────────────────────────────────────────────
    def get_reportes(self) -> dict:
        return {
            "total_usuarios": len(self.usuario_repo.get_all()),
            "total_ejercicios": len(self.ejercicio_repo.get_all()),
            "mensaje": "Reportes generados exitosamente",
        }
