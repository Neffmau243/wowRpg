from sqlalchemy.orm import Session

from app.repositories.item_repository import ItemRepository
from app.repositories.usuario_repository import UsuarioRepository
from app.models.usuario import Usuario
from app.schemas.inventario import InventarioItemOut, TiendaItemOut, EquiparItemOut, ComprarItemOut
from app.core.exceptions import NotFoundError, BadRequestError


class InventarioService:
    def __init__(self, db: Session):
        self.item_repo = ItemRepository(db)
        self.usuario_repo = UsuarioRepository(db)

    def get_inventario(self, usuario: Usuario) -> list[InventarioItemOut]:
        inventario = self.item_repo.get_inventario_usuario(usuario.id)
        resultado = []
        for entry in inventario:
            item = entry.item
            resultado.append(InventarioItemOut(
                id=entry.id,
                item_id=item.id,
                nombre=item.nombre,
                tipo=item.tipo.value if hasattr(item.tipo, "value") else item.tipo,
                rareza=item.rareza.value if hasattr(item.rareza, "value") else item.rareza,
                bono_fuerza=item.bono_fuerza,
                bono_defensa=item.bono_defensa,
                bono_velocidad=item.bono_velocidad,
                cantidad=entry.cantidad,
                equipado=entry.equipado,
            ))
        return resultado

    def equipar_item(self, usuario: Usuario, item_id: int) -> EquiparItemOut:
        inventario = self.item_repo.equipar_item(usuario.id, item_id)
        return EquiparItemOut(
            mensaje=f"Item '{inventario.item.nombre}' equipado",
            equipado=True,
        )

    def get_tienda(self) -> list[TiendaItemOut]:
        items = self.item_repo.get_all()
        return [
            TiendaItemOut(
                id=item.id,
                nombre=item.nombre,
                tipo=item.tipo.value if hasattr(item.tipo, "value") else item.tipo,
                rareza=item.rareza.value if hasattr(item.rareza, "value") else item.rareza,
                bono_fuerza=item.bono_fuerza,
                bono_defensa=item.bono_defensa,
                bono_velocidad=item.bono_velocidad,
                precio_monedas=item.precio_monedas,
            )
            for item in items
        ]

    def comprar_item(self, usuario: Usuario, item_id: int) -> ComprarItemOut:
        item = self.item_repo.get_by_id(item_id)
        if not item:
            raise NotFoundError("Item no encontrado")

        if usuario.monedas < item.precio_monedas:
            raise BadRequestError(
                f"Monedas insuficientes. Necesitas {item.precio_monedas}, tienes {usuario.monedas}"
            )

        monedas_restantes = usuario.monedas - item.precio_monedas
        self.usuario_repo.update(usuario, monedas=monedas_restantes)
        self.item_repo.agregar_al_inventario(usuario.id, item.id)

        return ComprarItemOut(
            mensaje=f"Has comprado '{item.nombre}' por {item.precio_monedas} monedas",
            monedas_restantes=monedas_restantes,
        )
