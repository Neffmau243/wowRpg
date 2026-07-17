from sqlalchemy.orm import Session
from jose import JWTError

from app.repositories.usuario_repository import UsuarioRepository
from app.core.security import (
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
)
from app.schemas.auth import TokenResponse
from app.core.exceptions import (
    UnauthorizedError,
    DuplicateError,
    NotFoundError,
)


class AuthService:
    def __init__(self, db: Session):
        self.usuario_repo = UsuarioRepository(db)

    def register(self, nombre_usuario: str, email: str, password: str) -> TokenResponse:
        if self.usuario_repo.get_by_email(email):
            raise DuplicateError("El email ya está registrado")

        if self.usuario_repo.get_by_nombre_usuario(nombre_usuario):
            raise DuplicateError("El nombre de usuario ya está en uso")

        usuario = self.usuario_repo.create(
            nombre_usuario=nombre_usuario,
            email=email,
            password=password,
        )

        return TokenResponse(
            access_token=create_access_token({"sub": str(usuario.id)}),
            refresh_token=create_refresh_token({"sub": str(usuario.id)}),
        )

    def login(self, email: str, password: str) -> TokenResponse:
        usuario = self.usuario_repo.get_by_email(email)
        if not usuario or not verify_password(password, usuario.password_hash):
            raise UnauthorizedError("Credenciales inválidas")

        return TokenResponse(
            access_token=create_access_token({"sub": str(usuario.id)}),
            refresh_token=create_refresh_token({"sub": str(usuario.id)}),
        )

    def refresh(self, refresh_token: str) -> TokenResponse:
        try:
            payload = decode_token(refresh_token)
            if payload.get("type") != "refresh":
                raise UnauthorizedError("Token no es de tipo refresh")

            sub: str | None = payload.get("sub")
            if not sub:
                raise UnauthorizedError("Token inválido")

            user_id = int(sub)
            usuario = self.usuario_repo.get_by_id(user_id)
            if not usuario:
                raise NotFoundError("Usuario no encontrado")

            return TokenResponse(
                access_token=create_access_token({"sub": str(usuario.id)}),
            )

        except (JWTError, ValueError):
            raise UnauthorizedError("Refresh token inválido o expirado")
