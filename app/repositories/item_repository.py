from sqlalchemy.orm import Session, selectinload
from app.models.item import Item, InventarioUsuario
from app.core.exceptions import NotFoundError


class ItemRepository:
    def __init__(self, db: Session):
        self.db = db

    # ── Items ────────────────────────────────────────────────────────
    def get_by_id(self, item_id: int) -> Item | None:
        return self.db.query(Item).filter(Item.id == item_id).first()

    def get_all(self, skip: int = 0, limit: int = 100) -> list[Item]:
        return self.db.query(Item).offset(skip).limit(limit).all()

    def get_by_tipo(self, tipo: str) -> list[Item]:
        return self.db.query(Item).filter(Item.tipo == tipo).all()

    def create(
        self,
        nombre: str,
        tipo: str,
        bono_fuerza: int = 0,
        bono_defensa: int = 0,
        bono_velocidad: int = 0,
        precio_monedas: int = 0,
        rareza: str = "comun",
    ) -> Item:
        item = Item(
            nombre=nombre,
            tipo=tipo,
            bono_fuerza=bono_fuerza,
            bono_defensa=bono_defensa,
            bono_velocidad=bono_velocidad,
            precio_monedas=precio_monedas,
            rareza=rareza,
        )
        self.db.add(item)
        self.db.commit()
        self.db.refresh(item)
        return item

    def update(self, item: Item, **kwargs) -> Item:
        for key, value in kwargs.items():
            if hasattr(item, key):
                setattr(item, key, value)
        self.db.commit()
        self.db.refresh(item)
        return item

    def delete(self, item: Item) -> None:
        self.db.delete(item)
        self.db.commit()

    # ── Inventario ───────────────────────────────────────────────────
    def get_inventario_usuario(self, usuario_id: int) -> list[InventarioUsuario]:
        return (
            self.db.query(InventarioUsuario)
            .options(selectinload(InventarioUsuario.item))
            .filter(InventarioUsuario.usuario_id == usuario_id)
            .all()
        )

    def get_item_inventario(self, usuario_id: int, item_id: int) -> InventarioUsuario | None:
        return (
            self.db.query(InventarioUsuario)
            .options(selectinload(InventarioUsuario.item))
            .filter(
                InventarioUsuario.usuario_id == usuario_id,
                InventarioUsuario.item_id == item_id,
            )
            .first()
        )

    def agregar_al_inventario(self, usuario_id: int, item_id: int, cantidad: int = 1) -> InventarioUsuario:
        existente = self.get_item_inventario(usuario_id, item_id)
        if existente:
            existente.cantidad += cantidad
            self.db.commit()
            self.db.refresh(existente)
            return existente

        inventario = InventarioUsuario(
            usuario_id=usuario_id,
            item_id=item_id,
            cantidad=cantidad,
        )
        self.db.add(inventario)
        self.db.commit()
        self.db.refresh(inventario)
        return inventario

    def equipar_item(self, usuario_id: int, item_id: int) -> InventarioUsuario:
        """Equipa un item del inventario (des-equipa los demás del mismo tipo)."""
        inventario = self.get_item_inventario(usuario_id, item_id)
        if not inventario:
            raise NotFoundError("El usuario no posee este item")

        # Des-equipar items del mismo tipo
        items_mismo_tipo = (
            self.db.query(InventarioUsuario)
            .join(Item)
            .filter(
                InventarioUsuario.usuario_id == usuario_id,
                InventarioUsuario.equipado.is_(True),
                Item.tipo == inventario.item.tipo,
            )
            .all()
        )
        for i in items_mismo_tipo:
            i.equipado = False

        inventario.equipado = True
        self.db.commit()
        self.db.refresh(inventario)
        return inventario

    def quitar_item(self, inventario: InventarioUsuario) -> None:
        self.db.delete(inventario)
        self.db.commit()
