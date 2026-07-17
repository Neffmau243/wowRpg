from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.config import get_settings
from app.dependencies import get_current_user
from app.schemas.auth import LoginRequest, TokenResponse, RefreshRequest
from app.schemas.usuario import UsuarioCreate, MeOut
from app.services.auth_service import AuthService
from app.models.usuario import Usuario
from app.core.rate_limiter import limiter

settings = get_settings()
router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/registro", response_model=TokenResponse, status_code=201)
@limiter.limit(settings.rate_limit_registro)
def registro(request: Request, data: UsuarioCreate, db: Session = Depends(get_db)):
    service = AuthService(db)
    return service.register(
        nombre_usuario=data.nombre_usuario,
        email=data.email,
        password=data.password,
    )


@router.post("/login", response_model=TokenResponse)
@limiter.limit(settings.rate_limit_login)
def login(request: Request, data: LoginRequest, db: Session = Depends(get_db)):
    service = AuthService(db)
    return service.login(email=data.email, password=data.password)


@router.post("/refresh", response_model=TokenResponse)
@limiter.limit(settings.rate_limit_refresh)
def refresh(request: Request, data: RefreshRequest, db: Session = Depends(get_db)):
    service = AuthService(db)
    return service.refresh(refresh_token=data.refresh_token)


@router.get("/me", response_model=MeOut)
def me(usuario: Usuario = Depends(get_current_user)):
    return MeOut(
        id=usuario.id,
        nombre_usuario=usuario.nombre_usuario,
        email=usuario.email,
        rol=usuario.rol,
    )
