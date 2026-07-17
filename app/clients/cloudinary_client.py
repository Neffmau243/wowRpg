"""
Cliente para integración con Cloudinary.
Encapsula la lógica de subida de imágenes (avatares, sprites, íconos)
para que los services no dependan directamente de la API externa.
"""
from app.core.config import get_settings

settings = get_settings()


class CloudinaryClient:
    """Cliente para operaciones con Cloudinary."""

    def __init__(self):
        self.cloud_name = settings.cloudinary_cloud_name
        self.api_key = settings.cloudinary_api_key
        self.api_secret = settings.cloudinary_api_secret
        self._habilitado = all([self.cloud_name, self.api_key, self.api_secret])

    def subir_imagen(self, archivo_binario: bytes, public_id: str) -> str | None:
        """
        Sube una imagen a Cloudinary y retorna la URL pública.
        Si no está configurado, retorna None.
        """
        if not self._habilitado:
            return None

        # TODO: Implementar subida real cuando se configure Cloudinary
        # import cloudinary
        # import cloudinary.uploader
        # cloudinary.config(
        #     cloud_name=self.cloud_name,
        #     api_key=self.api_key,
        #     api_secret=self.api_secret,
        # )
        # resultado = cloudinary.uploader.upload(archivo_binario, public_id=public_id)
        # return resultado["secure_url"]
        raise NotImplementedError("Cloudinary no está configurado todavía")

    @property
    def esta_habilitado(self) -> bool:
        return self._habilitado
