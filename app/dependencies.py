from fastapi import Depends, Header
from sqlalchemy.orm import Session
from jose import JWTError

from app.core.database import get_db
from app.core.security import decode_token
from app.core.exceptions import UnauthorizedError, ForbiddenError
from app.models.usuario import Usuario


def get_current_user(
    db: Session = Depends(get_db),
    authorization: str | None = Header(None),
) -> Usuario:
    """
    Dependencia que valida el token JWT del header Authorization
    y retorna el usuario autenticado.
    """
    if not authorization:
        raise UnauthorizedError("Header Authorization requerido. Use: Bearer <token>")

    if not authorization.startswith("Bearer "):
        raise UnauthorizedError("Formato de token inválido. Use: Bearer <token>")

    token = authorization.removeprefix("Bearer ")

    try:
        payload = decode_token(token)
        sub: str | None = payload.get("sub")
        if sub is None:
            raise UnauthorizedError("Token inválido: no contiene 'sub'")
        user_id = int(sub)
    except (JWTError, ValueError):
        raise UnauthorizedError("Token inválido o expirado")

    user = db.query(Usuario).filter(Usuario.id == user_id).first()
    if not user:
        raise UnauthorizedError("Usuario no encontrado")

    return user


def get_current_admin(current_user: Usuario = Depends(get_current_user)) -> Usuario:
    """
    Dependencia que verifica que el usuario autenticado tenga rol 'admin'.
    """
    if current_user.rol != "admin":
        raise ForbiddenError("Se requieren permisos de administrador")
    return current_user
