import time
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.core.config import get_settings
from app.core.exceptions import register_exception_handlers
from app.core.rate_limiter import limiter
from app.core.logging_config import setup_logging, get_logger

settings = get_settings()

# ── Logging ─────────────────────────────────────────────────────────
setup_logging()
logger = get_logger(__name__)

app = FastAPI(
    title="FitQuest / GymRPG API",
    description="Backend gamificado de ejercicios — convierte tus entrenamientos en un RPG",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# ── CORS ────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Ajustar en producción
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Middleware de logging de requests ───────────────────────────────
@app.middleware("http")
async def log_requests(request: Request, call_next):
    inicio = time.time()
    response = await call_next(request)
    duracion = time.time() - inicio
    logger.info(
        "%s %s → %s (%.0fms)",
        request.method,
        request.url.path,
        response.status_code,
        duracion * 1000,
    )
    return response


# ── Exception handlers ──────────────────────────────────────────────
register_exception_handlers(app)


# ── Routers ─────────────────────────────────────────────────────────
from app.routers import auth, usuarios, entrenamientos, combate
from app.routers import inventario, tienda, misiones, logros
from app.routers import ranking, mazmorras, admin

app.include_router(auth.router)
app.include_router(usuarios.router)
app.include_router(entrenamientos.router)
app.include_router(combate.router)
app.include_router(inventario.router)
app.include_router(tienda.router)
app.include_router(misiones.router)
app.include_router(logros.router)
app.include_router(ranking.router)
app.include_router(mazmorras.router)
app.include_router(admin.router)

logger.info("App iniciada — %d routers montados", 11)


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok", "version": "1.0.0"}
