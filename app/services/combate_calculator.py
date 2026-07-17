"""
Calculadora de efectos de combate — lógica de negocio pura, sin dependencias de BD.
Esta clase es fácil de testear unitariamente porque no toca bases de datos.
"""
from app.models.ejercicio import Ejercicio, TipoEfecto
from app.models.usuario import Usuario


class CombateCalculator:
    """Cálculos de daño, efectos y escudos — lógica pura sin side effects."""

    @staticmethod
    def calcular_efecto(
        ejercicio: Ejercicio,
        repeticiones: int,
        usuario: Usuario,
    ) -> tuple[int, str]:
        """
        Calcula el daño/efecto según el tipo de ejercicio y las stats del usuario.

        Returns:
            tuple[int, str]: (valor_del_efecto, nombre_del_efecto)
        """
        base = ejercicio.valor_base * repeticiones
        bono_fuerza = usuario.fuerza * 2
        bono_velocidad = usuario.velocidad * 1

        match ejercicio.tipo_efecto:
            case TipoEfecto.DANO_FISICO:
                return (base + bono_fuerza, "daño_fisico")
            case TipoEfecto.CRITICO:
                return ((base + bono_fuerza) * 2, "critico")
            case TipoEfecto.ESCUDO:
                return (base + bono_velocidad, "escudo")
            case TipoEfecto.MAGIA:
                return (base + bono_fuerza + bono_velocidad, "magia")
            case TipoEfecto.RECUPERACION:
                return (base + (usuario.defensa * 1), "recuperacion")
            case _:
                return (base, "daño_fisico")

    @staticmethod
    def calcular_escudo_y_danio(
        escudo_actual: int, dano_total: int
    ) -> tuple[int, int]:
        """
        Calcula cuánto escudo queda y cuánto daño pasa después del escudo.

        Returns:
            tuple[int, int]: (escudo_restante, danio_final)
        """
        if escudo_actual <= 0:
            return (0, dano_total)

        danio_final = max(0, dano_total - escudo_actual)
        escudo_restante = max(0, escudo_actual - dano_total)
        return (escudo_restante, danio_final)

    @staticmethod
    def verificar_derrota(vida_restante: int) -> bool:
        """Determina si un enemigo está derrotado según su vida restante."""
        return vida_restante <= 0
