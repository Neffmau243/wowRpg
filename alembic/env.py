from logging.config import fileConfig
from sqlalchemy import engine_from_config, pool
from alembic import context

from app.core.database import Base
from app.core.config import get_settings

# Importar todos los modelos para que Alembic los detecte
from app.models import (  # noqa: F401
    Usuario,
    Personaje,
    Ejercicio,
    Enemigo,
    Mazmorra,
    PisoMazmorra,
    Mision,
    MisionProgresoUsuario,
    Logro,
    LogroUsuario,
    Item,
    InventarioUsuario,
    Entrenamiento,
    EntrenamientoDetalle,
    CombateActivo,
)

config = context.config
settings = get_settings()

# Usar la URL de la BD desde .env
config.set_main_option("sqlalchemy.url", settings.database_url)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
