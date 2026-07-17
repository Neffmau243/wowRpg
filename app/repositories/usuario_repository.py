from sqlalchemy.orm import Session, selectinload
from app.models.usuario import Usuario
from app.core.security import hash_password


class UsuarioRepository:
    def __init__(self, db: Session):
        self.db = db

    # ── Lectura ─────────────────────────────────────────────────────
    def get_by_id(self, usuario_id: int) -> Usuario | None:
        return self.db.query(Usuario).filter(Usuario.id == usuario_id).first()

    def get_by_email(self, email: str) -> Usuario | None:
        return self.db.query(Usuario).filter(Usuario.email == email).first()

    def get_by_nombre_usuario(self, nombre_usuario: str) -> Usuario | None:
        return self.db.query(Usuario).filter(Usuario.nombre_usuario == nombre_usuario).first()

    def get_all(self, skip: int = 0, limit: int = 100) -> list[Usuario]:
        return self.db.query(Usuario).offset(skip).limit(limit).all()

    def get_by_id_with_relations(
        self, usuario_id: int,
        load_personaje: bool = False,
        load_misiones: bool = False,
        load_logros: bool = False,
    ) -> Usuario | None:
        """Carga un usuario con relaciones específicas cargadas explícitamente."""
        query = self.db.query(Usuario).filter(Usuario.id == usuario_id)
        if load_personaje:
            query = query.options(selectinload(Usuario.personaje))
        if load_misiones:
            query = query.options(selectinload(Usuario.misiones_progreso))
        if load_logros:
            query = query.options(selectinload(Usuario.logros_obtenidos))
        return query.first()

    # ── Escritura ───────────────────────────────────────────────────
    def create(self, nombre_usuario: str, email: str, password: str, rol: str = "usuario") -> Usuario:
        usuario = Usuario(
            nombre_usuario=nombre_usuario,
            email=email,
            password_hash=hash_password(password),
            rol=rol,
        )
        self.db.add(usuario)
        self.db.commit()
        self.db.refresh(usuario)
        return usuario

    def update(self, usuario: Usuario, **kwargs) -> Usuario:
        for key, value in kwargs.items():
            if key == "password":
                setattr(usuario, "password_hash", hash_password(value))
            elif hasattr(usuario, key):
                setattr(usuario, key, value)
        self.db.commit()
        self.db.refresh(usuario)
        return usuario

    def delete(self, usuario: Usuario) -> None:
        self.db.delete(usuario)
        self.db.commit()

    # ── Rachas ──────────────────────────────────────────────────────
    def actualizar_racha(self, usuario: Usuario, fecha_actual) -> Usuario:
        """
        Actualiza la racha de días consecutivos de entrenamiento.
        El service ya evaluó la condición; esto solo persiste.
        """
        from datetime import timedelta

        ultima = usuario.ultima_conexion

        if ultima.date() < fecha_actual.date():
            if ultima.date() == (fecha_actual - timedelta(days=1)).date():
                usuario.racha_dias += 1
            else:
                usuario.racha_dias = 1

            usuario.ultima_conexion = fecha_actual
            self.db.commit()
            self.db.refresh(usuario)

        return usuario

    # ── Progreso ────────────────────────────────────────────────────
    def add_experiencia(self, usuario: Usuario, xp: int) -> Usuario:
        usuario.experiencia += xp
        self._verificar_subida_nivel(usuario)
        self.db.commit()
        self.db.refresh(usuario)
        return usuario

    def add_monedas(self, usuario: Usuario, monedas: int) -> Usuario:
        usuario.monedas += monedas
        self.db.commit()
        self.db.refresh(usuario)
        return usuario

    def _verificar_subida_nivel(self, usuario: Usuario) -> None:
        """Lógica simple de subida de nivel: cada 100 XP = 1 nivel."""
        xp_requerida = usuario.nivel * 100
        while usuario.experiencia >= xp_requerida:
            usuario.experiencia -= xp_requerida
            usuario.nivel += 1
            usuario.vida_maxima += 10
            usuario.energia_maxima += 5
            usuario.fuerza += 2
            usuario.defensa += 1
            usuario.velocidad += 1
            usuario.vida_actual = usuario.vida_maxima
            usuario.energia_actual = usuario.energia_maxima
            xp_requerida = usuario.nivel * 100
