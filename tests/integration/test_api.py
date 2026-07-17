"""
Tests de integración para endpoints críticos de FitQuest.
Usa SQLite en memoria (configurado en conftest.py) para aislar pruebas de la BD real.
"""
import pytest
from datetime import date, timedelta
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.usuario import Usuario, RolUsuario
from app.models.personaje import Personaje
from app.models.ejercicio import Ejercicio, TipoEfecto
from app.models.enemigo import Enemigo
from app.models.mazmorra import Mazmorra, PisoMazmorra, Dificultad
from app.models.mision import Mision
from app.models.logro import Logro
from app.models.item import Item, TipoItem, Rareza
from app.models.entrenamiento import Entrenamiento


# ═══════════════════════════════════════════════════════════════════
#  HELPERS
# ═══════════════════════════════════════════════════════════════════

def _crear_admin(db: Session) -> Usuario:
    admin = Usuario(
        nombre_usuario="admin",
        email="admin@test.com",
        password_hash=hash_password("admin123"),
        rol=RolUsuario.ADMIN,
        nivel=10, experiencia=500, monedas=9999,
        fuerza=50, defensa=50, velocidad=50,
        vida_actual=200, vida_maxima=200,
        energia_actual=150, energia_maxima=150,
    )
    db.add(admin)
    db.commit()
    return admin


def _crear_usuario(db: Session) -> Usuario:
    user = Usuario(
        nombre_usuario="jugador1",
        email="user@test.com",
        password_hash=hash_password("user123"),
        nivel=1, experiencia=0, monedas=100,
        fuerza=10, defensa=10, velocidad=10,
    )
    db.add(user)
    db.commit()
    return user


def _crear_personajes(db: Session) -> list[Personaje]:
    personajes = [
        Personaje(nombre="Guerrero", descripcion="Fuerza", bono_fuerza=5, bono_defensa=5, bono_velocidad=0),
        Personaje(nombre="Mago", descripcion="Magia", bono_fuerza=0, bono_defensa=2, bono_velocidad=3),
    ]
    db.add_all(personajes)
    db.commit()
    return personajes


def _crear_ejercicios(db: Session) -> list[Ejercicio]:
    ejercicios = [
        Ejercicio(nombre="Sentadilla", tipo_efecto=TipoEfecto.DANO_FISICO, valor_base=15),
        Ejercicio(nombre="Flexion", tipo_efecto=TipoEfecto.DANO_FISICO, valor_base=12),
        Ejercicio(nombre="Burpee", tipo_efecto=TipoEfecto.CRITICO, valor_base=8),
        Ejercicio(nombre="Plancha", tipo_efecto=TipoEfecto.ESCUDO, valor_base=10),
        Ejercicio(nombre="Abdominal", tipo_efecto=TipoEfecto.RECUPERACION, valor_base=8),
    ]
    db.add_all(ejercicios)
    db.commit()
    return ejercicios


def _crear_enemigos(db: Session) -> list[Enemigo]:
    enemigos = [
        Enemigo(nombre="Slime", vida_maxima=50, ataque=5, defensa=2, xp_otorgada=15, monedas_otorgadas=5),
        Enemigo(nombre="Esqueleto", vida_maxima=80, ataque=10, defensa=5, xp_otorgada=25, monedas_otorgadas=8),
        Enemigo(nombre="Jefe Troll", vida_maxima=300, ataque=20, defensa=10, xp_otorgada=100, monedas_otorgadas=50, es_jefe=True),
    ]
    db.add_all(enemigos)
    db.commit()
    return enemigos


def _crear_mazmorras(db: Session, enemigos: list[Enemigo]) -> list[Mazmorra]:
    mazmorras = [
        Mazmorra(nombre="Mazmorra Test", fecha_disponible=date.today(), numero_pisos=2, dificultad=Dificultad.FACIL),
        Mazmorra(nombre="Mazmorra Futura", fecha_disponible=date.today() + timedelta(days=5), numero_pisos=1, dificultad=Dificultad.MEDIA),
    ]
    db.add_all(mazmorras)
    db.commit()

    # Pisos
    pisos = [
        PisoMazmorra(mazmorra_id=mazmorras[0].id, numero_piso=1, ejercicios_requeridos={"Sentadilla": 10}, enemigo_id=enemigos[0].id),
        PisoMazmorra(mazmorra_id=mazmorras[0].id, numero_piso=2, ejercicios_requeridos={"Flexion": 5}, enemigo_id=enemigos[1].id),
        PisoMazmorra(mazmorra_id=mazmorras[1].id, numero_piso=1, ejercicios_requeridos={"Burpee": 5}),
    ]
    db.add_all(pisos)
    db.commit()
    return mazmorras


def _crear_items(db: Session) -> list[Item]:
    items = [
        Item(nombre="Espada de Madera", tipo=TipoItem.ARMA, bono_fuerza=3, precio_monedas=50, rareza=Rareza.COMUN),
        Item(nombre="Pocion de Vida", tipo=TipoItem.CONSUMIBLE, precio_monedas=25, rareza=Rareza.COMUN),
    ]
    db.add_all(items)
    db.commit()
    return items


def _crear_misiones(db: Session) -> list[Mision]:
    misiones = [
        Mision(nombre="Primeros Pasos", descripcion="10 sentadillas", objetivo={"Sentadilla": 10}, recompensa_xp=50, recompensa_monedas=20),
        Mision(nombre="Calentamiento", descripcion="20 reps", objetivo={"repeticiones": 20}, recompensa_xp=100, recompensa_monedas=30),
    ]
    db.add_all(misiones)
    db.commit()
    return misiones


def _crear_logros(db: Session) -> list[Logro]:
    logros = [
        Logro(nombre="Primer Ejercicio", descripcion="Completa tu primer entrenamiento", condicion={"tipo": "entrenamientos", "cantidad": 1}),
        Logro(nombre="Dedicado", descripcion="Completa 10 entrenamientos", condicion={"tipo": "entrenamientos", "cantidad": 10}),
    ]
    db.add_all(logros)
    db.commit()
    return logros


def _login_admin(client: TestClient) -> str:
    resp = client.post("/auth/login", json={"email": "admin@test.com", "password": "admin123"})
    return resp.json()["access_token"]


def _login_user(client: TestClient) -> str:
    resp = client.post("/auth/login", json={"email": "user@test.com", "password": "user123"})
    return resp.json()["access_token"]


def _auth_header(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


# ═══════════════════════════════════════════════════════════════════
#  FIXTURES
# ═══════════════════════════════════════════════════════════════════

@pytest.fixture(scope="function")
def seed_basico(db_session: Session):
    """Siembra datos mínimos: admin, usuario, personajes."""
    _crear_admin(db_session)
    _crear_usuario(db_session)
    _crear_personajes(db_session)


@pytest.fixture(scope="function")
def seed_completo(db_session: Session):
    """Siembra datos completos para pruebas que necesitan todo."""
    _crear_admin(db_session)
    _crear_usuario(db_session)
    _crear_personajes(db_session)
    ejercicios = _crear_ejercicios(db_session)
    enemigos = _crear_enemigos(db_session)
    _crear_mazmorras(db_session, enemigos)
    _crear_items(db_session)
    _crear_misiones(db_session)
    _crear_logros(db_session)
    return ejercicios, enemigos


# ═══════════════════════════════════════════════════════════════════
#  AUTH
# ═══════════════════════════════════════════════════════════════════

class TestAuth:
    def test_registro_exitoso(self, client: TestClient, db_session: Session):
        """Registrar un nuevo usuario retorna tokens."""
        resp = client.post("/auth/registro", json={
            "nombre_usuario": "nuevo",
            "email": "nuevo@test.com",
            "password": "password123",
        })
        assert resp.status_code == 201
        data = resp.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    def test_registro_email_duplicado(self, client: TestClient, seed_basico):
        """Registrar con email existente da 409."""
        resp = client.post("/auth/registro", json={
            "nombre_usuario": "otro",
            "email": "admin@test.com",
            "password": "password123",
        })
        assert resp.status_code == 409
        assert "ya está registrado" in resp.json()["detail"]

    def test_registro_usuario_duplicado(self, client: TestClient, seed_basico):
        """Registrar con nombre de usuario existente da 409."""
        resp = client.post("/auth/registro", json={
            "nombre_usuario": "admin",
            "email": "otro@test.com",
            "password": "password123",
        })
        assert resp.status_code == 409
        assert "ya está en uso" in resp.json()["detail"]

    def test_login_exitoso(self, client: TestClient, seed_basico):
        """Login con credenciales correctas retorna tokens."""
        resp = client.post("/auth/login", json={
            "email": "user@test.com",
            "password": "user123",
        })
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    def test_login_credenciales_invalidas(self, client: TestClient, seed_basico):
        """Login con contraseña incorrecta da 401."""
        resp = client.post("/auth/login", json={
            "email": "user@test.com",
            "password": "wrongpass",
        })
        assert resp.status_code == 401
        assert "Credenciales inválidas" in resp.json()["detail"]

    def test_me_autenticado(self, client: TestClient, seed_basico):
        """GET /auth/me devuelve datos del usuario autenticado."""
        token = _login_user(client)
        resp = client.get("/auth/me", headers=_auth_header(token))
        assert resp.status_code == 200
        data = resp.json()
        assert data["email"] == "user@test.com"
        assert data["nombre_usuario"] == "jugador1"

    def test_me_sin_token(self, client: TestClient, seed_basico):
        """GET /auth/me sin token da 401."""
        resp = client.get("/auth/me")
        assert resp.status_code == 401

    def test_refresh_token(self, client: TestClient, seed_basico):
        """POST /auth/refresh con refresh token válido renueva access token."""
        login_resp = client.post("/auth/login", json={
            "email": "user@test.com", "password": "user123",
        })
        refresh_token = login_resp.json()["refresh_token"]

        resp = client.post("/auth/refresh", json={"refresh_token": refresh_token})
        assert resp.status_code == 200
        assert "access_token" in resp.json()


# ═══════════════════════════════════════════════════════════════════
#  RANKING
# ═══════════════════════════════════════════════════════════════════

class TestRanking:
    def test_ranking_por_nivel(self, client: TestClient, seed_basico):
        """GET /ranking con tipo=nivel retorna ranking ordenado."""
        resp = client.get("/ranking?tipo=nivel&limite=10")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) > 0
        # admin tiene nivel 10, user nivel 1
        assert data[0]["nombre_usuario"] == "admin"

    def test_ranking_por_xp(self, client: TestClient, seed_basico):
        """GET /ranking con tipo=xp retorna ranking ordenado por experiencia."""
        resp = client.get("/ranking?tipo=xp&limite=10")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) >= 2

    def test_ranking_por_repeticiones(self, client: TestClient, seed_completo):
        """GET /ranking con tipo=repeticiones funciona sin error NULLS LAST."""
        resp = client.get("/ranking?tipo=repeticiones&limite=10")
        assert resp.status_code == 200
        data = resp.json()
        # Debe retornar una lista (puede estar vacía si no hay entrenamientos)
        assert isinstance(data, list)

    def test_ranking_tipo_invalido(self, client: TestClient, seed_basico):
        """GET /ranking con tipo inválido retorna lista vacía."""
        resp = client.get("/ranking?tipo=invalido")
        assert resp.status_code == 200
        assert resp.json() == []


# ═══════════════════════════════════════════════════════════════════
#  MAZMORRAS
# ═══════════════════════════════════════════════════════════════════

class TestMazmorras:
    def test_mazmorra_diaria_hoy(self, client: TestClient, seed_completo):
        """GET /mazmorras/diaria retorna la mazmorra de hoy."""
        token = _login_user(client)
        resp = client.get("/mazmorras/diaria", headers=_auth_header(token))
        assert resp.status_code == 200
        data = resp.json()
        assert data["nombre"] == "Mazmorra Test"
        assert data["dificultad"] == "facil"
        assert data["numero_pisos"] == 2

    def test_mazmorra_diaria_fallback(self, client: TestClient, db_session: Session):
        """Si no hay mazmorra con fecha de hoy, usa el fallback a la primera disponible."""
        _crear_admin(db_session)
        _crear_usuario(db_session)
        # Crear mazmorra SIN fecha_disponible (se usará get_first como fallback)
        m = Mazmorra(nombre="Mazmorra Fallback", numero_pisos=1, dificultad=Dificultad.FACIL)
        db_session.add(m)
        db_session.commit()

        token = _login_user(client)
        resp = client.get("/mazmorras/diaria", headers=_auth_header(token))
        assert resp.status_code == 200
        assert resp.json()["nombre"] == "Mazmorra Fallback"

    def test_mazmorra_pisos(self, client: TestClient, seed_completo):
        """GET /mazmorras/{id}/pisos retorna la estructura completa con enemigos."""
        token = _login_user(client)
        resp = client.get("/mazmorras/1/pisos", headers=_auth_header(token))
        assert resp.status_code == 200
        data = resp.json()
        assert data["mazmorra"]["nombre"] == "Mazmorra Test"
        assert len(data["pisos"]) == 2
        # Primer piso debe tener un enemigo (Slime)
        assert data["pisos"][0]["enemigo"] is not None
        assert data["pisos"][0]["enemigo"]["nombre"] == "Slime"

    def test_mazmorra_avanzar_piso(self, client: TestClient, seed_completo):
        """POST /mazmorras/{id}/avanzar permite avanzar al siguiente piso."""
        token = _login_user(client)
        resp = client.post("/mazmorras/1/avanzar?piso_actual=1", headers=_auth_header(token))
        assert resp.status_code == 200
        data = resp.json()
        assert data["mazmorra_completada"] is False
        assert data["siguiente_piso"]["numero"] == 2


# ═══════════════════════════════════════════════════════════════════
#  COMBATE
# ═══════════════════════════════════════════════════════════════════

class TestCombate:
    def test_estado_sin_combate(self, client: TestClient, seed_basico):
        """GET /combate/estado retorna null si no hay combate activo."""
        token = _login_user(client)
        resp = client.get("/combate/estado", headers=_auth_header(token))
        assert resp.status_code == 200
        assert resp.json() is None

    def test_iniciar_combate(self, client: TestClient, seed_completo):
        """POST /combate/iniciar crea un combate contra un enemigo."""
        token = _login_user(client)
        resp = client.post("/combate/iniciar", headers=_auth_header(token), json={"enemigo_id": 1})
        assert resp.status_code == 201
        data = resp.json()
        assert data["enemigo_nombre"] == "Slime"
        assert data["vida_enemigo_actual"] == 50
        assert "escudo_activo" in data

    def test_iniciar_combate_enemigo_inexistente(self, client: TestClient, seed_basico):
        """POST /combate/iniciar con enemigo que no existe da 404."""
        token = _login_user(client)
        resp = client.post("/combate/iniciar", headers=_auth_header(token), json={"enemigo_id": 999})
        assert resp.status_code == 404

    def test_flujo_completo_combate(self, client: TestClient, seed_completo):
        """Flujo completo: iniciar combate → registrar repetición → finalizar."""
        token = _login_user(client)

        # 1. Iniciar combate contra Esqueleto
        resp = client.post("/combate/iniciar", headers=_auth_header(token), json={"enemigo_id": 2})
        assert resp.status_code == 201
        assert resp.json()["enemigo_nombre"] == "Esqueleto"

        # 2. Registrar repetición (Sentadilla - daño físico)
        resp = client.post("/entrenamientos/repeticion", headers=_auth_header(token), json={
            "ejercicio_id": 1, "repeticiones": 3,
        })
        assert resp.status_code == 200
        data = resp.json()
        assert data["efecto_aplicado"] == "daño_fisico"
        assert data["dano_infligido"] > 0
        assert data["vida_enemigo_restante"] >= 0

        # 3. Repetir hasta derrotar al enemigo
        while True:
            resp = client.post("/entrenamientos/repeticion", headers=_auth_header(token), json={
                "ejercicio_id": 1, "repeticiones": 5,
            })
            data = resp.json()
            if data["enemigo_derrotado"]:
                assert data["xp_ganada"] > 0
                assert data["monedas_ganadas"] > 0
                break
            assert resp.status_code == 200

        # 4. Verificar que el combate se cerró
        resp = client.get("/combate/estado", headers=_auth_header(token))
        assert resp.json() is None

        # 5. Finalizar entrenamiento
        resp = client.post("/entrenamientos/finalizar", headers=_auth_header(token), json={
            "duracion_segundos": 600,
        })
        assert resp.status_code == 200
        assert resp.json()["duracion_segundos"] == 600

    def test_repeticion_sin_combate(self, client: TestClient, seed_completo):
        """Registrar repetición sin combate activo da 400."""
        token = _login_user(client)
        resp = client.post("/entrenamientos/repeticion", headers=_auth_header(token), json={
            "ejercicio_id": 1, "repeticiones": 5,
        })
        assert resp.status_code == 400
        assert "combate activo" in resp.json()["detail"]


# ═══════════════════════════════════════════════════════════════════
#  USUARIOS
# ═══════════════════════════════════════════════════════════════════

class TestUsuarios:
    def test_get_perfil(self, client: TestClient, seed_basico):
        """GET /usuarios/perfil retorna datos del usuario autenticado."""
        token = _login_user(client)
        resp = client.get("/usuarios/perfil", headers=_auth_header(token))
        assert resp.status_code == 200
        data = resp.json()
        assert data["email"] == "user@test.com"
        assert data["nombre_usuario"] == "jugador1"
        assert "personaje_nombre" in data

    def test_update_perfil(self, client: TestClient, seed_basico):
        """PUT /usuarios/perfil actualiza datos del usuario."""
        token = _login_user(client)
        resp = client.put("/usuarios/perfil", headers=_auth_header(token), json={
            "nombre_usuario": "jugador_actualizado",
        })
        assert resp.status_code == 200
        assert resp.json()["nombre_usuario"] == "jugador_actualizado"

    def test_seleccionar_personaje(self, client: TestClient, seed_basico):
        """PUT /usuarios/personaje asigna un personaje al usuario."""
        token = _login_user(client)
        resp = client.put("/usuarios/personaje?personaje_id=1", headers=_auth_header(token))
        assert resp.status_code == 200
        data = resp.json()
        assert data["personaje_id"] == 1

    def test_seleccionar_personaje_inexistente(self, client: TestClient, seed_basico):
        """Seleccionar personaje que no existe da 404."""
        token = _login_user(client)
        resp = client.put("/usuarios/personaje?personaje_id=999", headers=_auth_header(token))
        assert resp.status_code == 404

    def test_estadisticas(self, client: TestClient, seed_basico):
        """GET /usuarios/estadisticas retorna estadísticas del usuario."""
        token = _login_user(client)
        resp = client.get("/usuarios/estadisticas", headers=_auth_header(token))
        assert resp.status_code == 200
        data = resp.json()
        assert "total_entrenamientos" in data
        assert "logros_obtenidos" in data
        assert "racha_dias" in data

    def test_historial_vacio(self, client: TestClient, seed_basico):
        """GET /usuarios/historial retorna lista vacía si no hay entrenamientos."""
        token = _login_user(client)
        resp = client.get("/usuarios/historial?limit=5", headers=_auth_header(token))
        assert resp.status_code == 200
        assert resp.json() == []

    def test_historial_con_entrenamientos(self, client: TestClient, seed_completo):
        """GET /usuarios/historial retorna entrenamientos realizados."""
        token = _login_user(client)

        # Hacer un entrenamiento primero
        client.post("/combate/iniciar", headers=_auth_header(token), json={"enemigo_id": 1})
        # Matar al enemigo con varias repeticiones
        for _ in range(5):
            resp = client.post("/entrenamientos/repeticion", headers=_auth_header(token), json={
                "ejercicio_id": 1, "repeticiones": 10,
            })
            if resp.json().get("enemigo_derrotado"):
                break
        client.post("/entrenamientos/finalizar", headers=_auth_header(token), json={"duracion_segundos": 300})

        # Verificar historial
        resp = client.get("/usuarios/historial?limit=5", headers=_auth_header(token))
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) > 0
        assert "detalles" in data[0]


# ═══════════════════════════════════════════════════════════════════
#  ADMIN
# ═══════════════════════════════════════════════════════════════════

class TestAdmin:
    def test_list_usuarios(self, client: TestClient, seed_basico):
        """GET /admin/usuarios lista todos los usuarios."""
        token = _login_admin(client)
        resp = client.get("/admin/usuarios", headers=_auth_header(token))
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) >= 2

    def test_list_ejercicios(self, client: TestClient, seed_completo):
        """GET /admin/ejercicios lista ejercicios."""
        token = _login_admin(client)
        resp = client.get("/admin/ejercicios", headers=_auth_header(token))
        assert resp.status_code == 200
        assert len(resp.json()) >= 5

    def test_create_ejercicio(self, client: TestClient, seed_basico):
        """POST /admin/ejercicios crea un nuevo ejercicio."""
        token = _login_admin(client)
        resp = client.post("/admin/ejercicios?nombre=Test&tipo_efecto=daño_fisico&valor_base=10",
                           headers=_auth_header(token))
        assert resp.status_code == 201
        assert resp.json()["nombre"] == "Test"

    def test_delete_ejercicio_con_mensaje(self, client: TestClient, seed_completo):
        """DELETE /admin/ejercicios/{id} retorna mensaje de confirmación (ya no 204)."""
        token = _login_admin(client)
        resp = client.delete("/admin/ejercicios/1", headers=_auth_header(token))
        assert resp.status_code == 200
        data = resp.json()
        assert "mensaje" in data
        assert "eliminado" in data["mensaje"]
        assert data["id"] == 1

    def test_delete_ejercicio_inexistente(self, client: TestClient, seed_basico):
        """DELETE /admin/ejercicios/{id} con ID inexistente da 404."""
        token = _login_admin(client)
        resp = client.delete("/admin/ejercicios/999", headers=_auth_header(token))
        assert resp.status_code == 404
        assert "no encontrado" in resp.json()["detail"]

    def test_delete_enemigo_con_mensaje(self, client: TestClient, seed_completo):
        """DELETE /admin/enemigos/{id} retorna mensaje de confirmación."""
        token = _login_admin(client)
        resp = client.delete("/admin/enemigos/1", headers=_auth_header(token))
        assert resp.status_code == 200
        assert "eliminado" in resp.json()["mensaje"]

    def test_delete_item_con_mensaje(self, client: TestClient, seed_completo):
        """DELETE /admin/items/{id} retorna mensaje de confirmación."""
        token = _login_admin(client)
        resp = client.delete("/admin/items/1", headers=_auth_header(token))
        assert resp.status_code == 200
        assert "eliminado" in resp.json()["mensaje"]

    def test_delete_mazmorra_con_mensaje(self, client: TestClient, seed_completo):
        """DELETE /admin/mazmorras/{id} retorna mensaje (femenino: eliminada)."""
        token = _login_admin(client)
        resp = client.delete("/admin/mazmorras/1", headers=_auth_header(token))
        assert resp.status_code == 200
        assert "eliminada" in resp.json()["mensaje"]

    def test_admin_sin_permisos(self, client: TestClient, seed_basico):
        """Usuario normal no puede acceder a endpoints admin."""
        token = _login_user(client)
        resp = client.get("/admin/usuarios", headers=_auth_header(token))
        assert resp.status_code == 403

    def test_get_reportes(self, client: TestClient, seed_completo):
        """GET /admin/reportes retorna estadísticas generales."""
        token = _login_admin(client)
        resp = client.get("/admin/reportes", headers=_auth_header(token))
        assert resp.status_code == 200
        data = resp.json()
        assert "total_usuarios" in data
        assert "total_ejercicios" in data


# ═══════════════════════════════════════════════════════════════════
#  INVENTARIO Y TIENDA
# ═══════════════════════════════════════════════════════════════════

class TestInventario:
    def test_inventario_vacio(self, client: TestClient, seed_basico):
        """GET /inventario retorna lista vacía si no tiene items."""
        token = _login_user(client)
        resp = client.get("/inventario", headers=_auth_header(token))
        assert resp.status_code == 200
        assert resp.json() == []

    def test_comprar_y_ver_inventario(self, client: TestClient, seed_completo):
        """Flujo: comprar un item, verlo en inventario, equiparlo."""
        token_user = _login_user(client)
        token_admin = _login_admin(client)

        # Obtener items de la tienda
        resp = client.get("/tienda", headers=_auth_header(token_user))
        assert resp.status_code == 200
        items = resp.json()
        assert len(items) > 0

        # Comprar item más barato (Pocion de Vida = 25 monedas, user tiene 100)
        resp = client.post("/tienda/comprar/2", headers=_auth_header(token_user))
        assert resp.status_code == 200
        assert resp.json()["monedas_restantes"] == 75

        # Ver inventario
        resp = client.get("/inventario", headers=_auth_header(token_user))
        assert resp.status_code == 200
        assert len(resp.json()) == 1
        assert resp.json()[0]["nombre"] == "Pocion de Vida"

    def test_comprar_sin_saldo(self, client: TestClient, db_session: Session, seed_completo):
        """Comprar item sin monedas suficientes da 400."""
        from app.models.usuario import Usuario

        # Poner al usuario con 0 monedas
        user = db_session.query(Usuario).filter(Usuario.email == "user@test.com").first()
        user.monedas = 0
        db_session.commit()

        token = _login_user(client)
        resp = client.post("/tienda/comprar/1", headers=_auth_header(token))
        assert resp.status_code == 400
        assert "Monedas insuficientes" in resp.json()["detail"]


# ═══════════════════════════════════════════════════════════════════
#  MISIONES
# ═══════════════════════════════════════════════════════════════════

class TestMisiones:
    def test_misiones_activas(self, client: TestClient, seed_completo):
        """GET /misiones/activas lista misiones disponibles."""
        token = _login_user(client)
        resp = client.get("/misiones/activas", headers=_auth_header(token))
        assert resp.status_code == 200
        assert len(resp.json()) >= 2

    def test_misiones_usuario(self, client: TestClient, seed_completo):
        """GET /misiones retorna progreso del usuario."""
        token = _login_user(client)
        resp = client.get("/misiones", headers=_auth_header(token))
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) >= 2
        # Verificar estructura de respuesta
        assert "progreso_actual" in data[0]
        assert "completada" in data[0]
        assert "recompensa_xp" in data[0]

    def test_reclamar_mision_sin_progreso(self, client: TestClient, seed_completo):
        """Reclamar misión sin haber progresado da 404."""
        token = _login_user(client)
        resp = client.post("/misiones/1/reclamar", headers=_auth_header(token))
        assert resp.status_code == 404
        assert "No tienes progreso" in resp.json()["detail"]


# ═══════════════════════════════════════════════════════════════════
#  LOGROS
# ═══════════════════════════════════════════════════════════════════

class TestLogros:
    def test_list_logros(self, client: TestClient, seed_completo):
        """GET /logros lista todos los logros disponibles."""
        resp = client.get("/logros")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) >= 2
        assert data[0]["nombre"] == "Primer Ejercicio"

    def test_logros_usuario(self, client: TestClient, seed_completo):
        """GET /logros/usuario retorna logros con estado del usuario."""
        token = _login_user(client)
        resp = client.get("/logros/usuario", headers=_auth_header(token))
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) >= 2
        # Todos deben empezar como no obtenidos
        assert all(not l["obtenido"] for l in data)


# ═══════════════════════════════════════════════════════════════════
#  HEALTH
# ═══════════════════════════════════════════════════════════════════

class TestHealth:
    def test_health_check(self, client: TestClient):
        """GET /health retorna estado del servidor."""
        resp = client.get("/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "ok"
        assert data["version"] == "1.0.0"
