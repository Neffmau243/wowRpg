from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies import get_current_admin
from app.services.admin_service import AdminService
from app.models.usuario import Usuario
from app.schemas.usuario import UsuarioOut

router = APIRouter(prefix="/admin", tags=["Admin"])


def _admin_only(admin: Usuario = Depends(get_current_admin)):
    return admin


# ── Usuarios ────────────────────────────────────────────────────────
@router.get("/usuarios", response_model=list[UsuarioOut])
def list_usuarios(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    _=Depends(_admin_only),
):
    return AdminService(db).list_usuarios(skip=skip, limit=limit)


@router.delete("/usuarios/{usuario_id}")
def delete_usuario(
    usuario_id: int,
    db: Session = Depends(get_db),
    _=Depends(_admin_only),
):
    return AdminService(db).delete_usuario(usuario_id)


# ── Ejercicios ──────────────────────────────────────────────────────
@router.get("/ejercicios", response_model=list[dict])
def list_ejercicios(db: Session = Depends(get_db), _=Depends(_admin_only)):
    return AdminService(db).list_ejercicios()


@router.post("/ejercicios", status_code=201)
def create_ejercicio(
    nombre: str, tipo_efecto: str, valor_base: int = 10, descripcion: str | None = None,
    db: Session = Depends(get_db), _=Depends(_admin_only),
):
    return AdminService(db).create_ejercicio(nombre=nombre, tipo_efecto=tipo_efecto, valor_base=valor_base, descripcion=descripcion)


@router.put("/ejercicios/{ejercicio_id}")
def update_ejercicio(
    ejercicio_id: int, nombre: str | None = None, tipo_efecto: str | None = None, valor_base: int | None = None,
    db: Session = Depends(get_db), _=Depends(_admin_only),
):
    return AdminService(db).update_ejercicio(ejercicio_id, nombre=nombre, tipo_efecto=tipo_efecto, valor_base=valor_base)


@router.delete("/ejercicios/{ejercicio_id}")
def delete_ejercicio(ejercicio_id: int, db: Session = Depends(get_db), _=Depends(_admin_only)):
    return AdminService(db).delete_ejercicio(ejercicio_id)


# ── Enemigos ────────────────────────────────────────────────────────
@router.get("/enemigos", response_model=list[dict])
def list_enemigos(db: Session = Depends(get_db), _=Depends(_admin_only)):
    return AdminService(db).list_enemigos()


@router.post("/enemigos", status_code=201)
def create_enemigo(
    nombre: str, vida_maxima: int, ataque: int, defensa: int,
    xp_otorgada: int = 10, monedas_otorgadas: int = 5, es_jefe: bool = False,
    db: Session = Depends(get_db), _=Depends(_admin_only),
):
    return AdminService(db).create_enemigo(
        nombre=nombre, vida_maxima=vida_maxima, ataque=ataque, defensa=defensa,
        xp_otorgada=xp_otorgada, monedas_otorgadas=monedas_otorgadas, es_jefe=es_jefe,
    )


@router.put("/enemigos/{enemigo_id}")
def update_enemigo(
    enemigo_id: int, nombre: str | None = None, vida_maxima: int | None = None,
    ataque: int | None = None, defensa: int | None = None,
    db: Session = Depends(get_db), _=Depends(_admin_only),
):
    return AdminService(db).update_enemigo(enemigo_id, nombre=nombre, vida_maxima=vida_maxima, ataque=ataque, defensa=defensa)


@router.delete("/enemigos/{enemigo_id}")
def delete_enemigo(enemigo_id: int, db: Session = Depends(get_db), _=Depends(_admin_only)):
    return AdminService(db).delete_enemigo(enemigo_id)


# ── Personajes ──────────────────────────────────────────────────────
@router.get("/personajes", response_model=list[dict])
def list_personajes(db: Session = Depends(get_db), _=Depends(_admin_only)):
    return AdminService(db).list_personajes()


@router.post("/personajes", status_code=201)
def create_personaje(
    nombre: str, descripcion: str | None = None,
    bono_fuerza: int = 0, bono_defensa: int = 0, bono_velocidad: int = 0,
    db: Session = Depends(get_db), _=Depends(_admin_only),
):
    return AdminService(db).create_personaje(nombre=nombre, descripcion=descripcion, bono_fuerza=bono_fuerza, bono_defensa=bono_defensa, bono_velocidad=bono_velocidad)


@router.delete("/personajes/{personaje_id}")
def delete_personaje(personaje_id: int, db: Session = Depends(get_db), _=Depends(_admin_only)):
    return AdminService(db).delete_personaje(personaje_id)


# ── Items ───────────────────────────────────────────────────────────
@router.get("/items", response_model=list[dict])
def list_items(db: Session = Depends(get_db), _=Depends(_admin_only)):
    return AdminService(db).list_items()


@router.post("/items", status_code=201)
def create_item(
    nombre: str, tipo: str, precio_monedas: int = 0, rareza: str = "comun",
    bono_fuerza: int = 0, bono_defensa: int = 0, bono_velocidad: int = 0,
    db: Session = Depends(get_db), _=Depends(_admin_only),
):
    return AdminService(db).create_item(nombre=nombre, tipo=tipo, precio_monedas=precio_monedas, rareza=rareza, bono_fuerza=bono_fuerza, bono_defensa=bono_defensa, bono_velocidad=bono_velocidad)


@router.delete("/items/{item_id}")
def delete_item(item_id: int, db: Session = Depends(get_db), _=Depends(_admin_only)):
    return AdminService(db).delete_item(item_id)


# ── Mazmorras ───────────────────────────────────────────────────────
@router.get("/mazmorras", response_model=list[dict])
def list_mazmorras(db: Session = Depends(get_db), _=Depends(_admin_only)):
    return AdminService(db).list_mazmorras()


@router.post("/mazmorras", status_code=201)
def create_mazmorra(
    nombre: str, numero_pisos: int = 1, dificultad: str = "facil",
    db: Session = Depends(get_db), _=Depends(_admin_only),
):
    return AdminService(db).create_mazmorra(nombre=nombre, numero_pisos=numero_pisos, dificultad=dificultad)


@router.delete("/mazmorras/{mazmorra_id}")
def delete_mazmorra(mazmorra_id: int, db: Session = Depends(get_db), _=Depends(_admin_only)):
    return AdminService(db).delete_mazmorra(mazmorra_id)


# ── Misiones ────────────────────────────────────────────────────────
@router.get("/misiones", response_model=list[dict])
def list_misiones(db: Session = Depends(get_db), _=Depends(_admin_only)):
    return AdminService(db).list_misiones()


@router.post("/misiones", status_code=201)
def create_mision(
    nombre: str, objetivo: dict, recompensa_xp: int = 0, recompensa_monedas: int = 0, descripcion: str | None = None,
    db: Session = Depends(get_db), _=Depends(_admin_only),
):
    return AdminService(db).create_mision(nombre=nombre, objetivo=objetivo, recompensa_xp=recompensa_xp, recompensa_monedas=recompensa_monedas, descripcion=descripcion)


@router.delete("/misiones/{mision_id}")
def delete_mision(mision_id: int, db: Session = Depends(get_db), _=Depends(_admin_only)):
    return AdminService(db).delete_mision(mision_id)


# ── Logros ──────────────────────────────────────────────────────────
@router.get("/logros", response_model=list[dict])
def list_logros(db: Session = Depends(get_db), _=Depends(_admin_only)):
    return AdminService(db).list_logros()


@router.post("/logros", status_code=201)
def create_logro(
    nombre: str, condicion: dict, descripcion: str | None = None, icono_url: str | None = None,
    db: Session = Depends(get_db), _=Depends(_admin_only),
):
    return AdminService(db).create_logro(nombre=nombre, condicion=condicion, descripcion=descripcion, icono_url=icono_url)


@router.delete("/logros/{logro_id}")
def delete_logro(logro_id: int, db: Session = Depends(get_db), _=Depends(_admin_only)):
    return AdminService(db).delete_logro(logro_id)


# ── Reportes ────────────────────────────────────────────────────────
@router.get("/reportes", response_model=dict)
def get_reportes(db: Session = Depends(get_db), _=Depends(_admin_only)):
    return AdminService(db).get_reportes()
