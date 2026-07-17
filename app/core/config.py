from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Base de datos
    db_host: str = "localhost"
    db_port: int = 3306
    db_name: str = "fitquest_db"
    db_user: str = "root"
    # ⚠️ db_password DEBE configurarse vía .env o variable de entorno
    db_password: str = ""

    # JWT
    # ⚠️ jwt_secret_key DEBE configurarse vía .env o variable de entorno
    #    ¡No usar el valor por defecto en producción!
    jwt_secret_key: str = ""
    jwt_algorithm: str = "HS256"
    jwt_access_expire_minutes: int = 30
    jwt_refresh_expire_days: int = 7

    # Rate limiting
    rate_limit_login: str = "10/minute"     # Intentos de login por minuto por IP
    rate_limit_registro: str = "3/minute"   # Registros por minuto por IP
    rate_limit_refresh: str = "5/minute"    # Refresh tokens por minuto por IP

    # Cloudinary (opcional)
    cloudinary_cloud_name: str | None = None
    cloudinary_api_key: str | None = None
    cloudinary_api_secret: str | None = None

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "extra": "ignore"}

    @property
    def database_url(self) -> str:
        return (
            f"mysql+mysqlconnector://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )

    def check_secrets(self):
        """Valida que los secrets requeridos estén configurados.
        Llama esto al iniciar la app en producción."""
        if not self.jwt_secret_key:
            raise ValueError(
                "JWT_SECRET_KEY no está configurada. "
                "Crea un archivo .env basado en .env.example "
                "o define la variable de entorno."
            )
        if not self.db_password:
            raise ValueError(
                "DB_PASSWORD no está configurada. "
                "Crea un archivo .env basado en .env.example "
                "o define la variable de entorno."
            )


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.check_secrets()  # Validar secrets al cargar configuración
    return settings
