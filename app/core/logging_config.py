"""
Configuración de logging estructurado para la app.
Proporciona logs con formato JSON-ready para producción y
formato legible para desarrollo.
"""
import logging
import sys
from datetime import datetime, timezone


# ── Formato personalizado ───────────────────────────────────────────
class FitQuestFormatter(logging.Formatter):
    """Formateador que incluye timestamp ISO, nivel, módulo y mensaje."""

    def format(self, record: logging.LogRecord) -> str:
        timestamp = datetime.now(timezone.utc).isoformat()
        return (
            f"[{timestamp}]"
            f" [{record.levelname:<7}]"
            f" {record.name}: {record.getMessage()}"
        )


# ── Handlers ────────────────────────────────────────────────────────
def _console_handler() -> logging.Handler:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(FitQuestFormatter())
    return handler


# ── Setup ───────────────────────────────────────────────────────────
def setup_logging(level: str = "INFO") -> None:
    """Configura el logging de la aplicación.

    Args:
        level: Nivel mínimo de log ("DEBUG", "INFO", "WARNING", "ERROR").
    """
    logger = logging.getLogger("fitquest")
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))

    # Evitar duplicar handlers si se llama varias veces
    if not logger.handlers:
        logger.addHandler(_console_handler())

    # Silenciar logs demasiado verbosos de librerías externas
    logging.getLogger("passlib").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    logging.getLogger("slowapi").setLevel(logging.WARNING)

    logger.info("Logging configurado — nivel %s", level)


def get_logger(name: str) -> logging.Logger:
    """Obtiene un logger para un módulo específico.

    Uso:
        logger = get_logger(__name__)
        logger.info("Mensaje")
        logger.error("Error: %s", detalle)
    """
    return logging.getLogger(f"fitquest.{name}")
