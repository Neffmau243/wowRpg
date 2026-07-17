"""
Script de seed para poblar la base de datos con datos iniciales.
Uso: py seed_data.py
"""
from app.core.database import engine, SessionLocal, Base
from app.core.security import hash_password
from app.core.logging_config import setup_logging, get_logger
from datetime import date, timedelta
from app.models import (
    Usuario, Personaje, Ejercicio, Enemigo, Item, Mision, Logro, Mazmorra, PisoMazmorra
)
from app.models.ejercicio import TipoEfecto
from app.models.item import TipoItem, Rareza

logger = get_logger("seed")


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        # ── 1. Personajes ──────────────────────────────────────────
        if not db.query(Personaje).first():
            personajes = [
                Personaje(nombre="Guerrero", descripcion="Alta fuerza y defensa", bono_fuerza=5, bono_defensa=5, bono_velocidad=0),
                Personaje(nombre="Mago", descripcion="Alto poder magico", bono_fuerza=0, bono_defensa=2, bono_velocidad=3),
                Personaje(nombre="Arquero", descripcion="Alta velocidad y criticos", bono_fuerza=2, bono_defensa=0, bono_velocidad=5),
            ]
            db.add_all(personajes)
            db.commit()
            logger.info("Personajes creados: Guerrero, Mago, Arquero")

        # ── 2. Ejercicios ──────────────────────────────────────────
        if not db.query(Ejercicio).first():
            ejercicios = [
                Ejercicio(nombre="Sentadilla", tipo_efecto=TipoEfecto.DANO_FISICO, valor_base=15, descripcion="Dano fisico base"),
                Ejercicio(nombre="Flexion", tipo_efecto=TipoEfecto.DANO_FISICO, valor_base=12, descripcion="Dano fisico"),
                Ejercicio(nombre="Burpee", tipo_efecto=TipoEfecto.CRITICO, valor_base=8, descripcion="Dano critico (x2)"),
                Ejercicio(nombre="Plancha", tipo_efecto=TipoEfecto.ESCUDO, valor_base=10, descripcion="Genera escudo"),
                Ejercicio(nombre="Jumping Jack", tipo_efecto=TipoEfecto.MAGIA, valor_base=7, descripcion="Dano magico"),
                Ejercicio(nombre="Abdominal", tipo_efecto=TipoEfecto.RECUPERACION, valor_base=8, descripcion="Recupera vida"),
            ]
            db.add_all(ejercicios)
            db.commit()
            logger.info("Ejercicios creados: Sentadilla, Flexion, Burpee, Plancha, Jumping Jack, Abdominal")

        # ── 3. Enemigos ────────────────────────────────────────────
        if not db.query(Enemigo).first():
            enemigos = [
                Enemigo(nombre="Slime", vida_maxima=50, ataque=5, defensa=2, xp_otorgada=15, monedas_otorgadas=5),
                Enemigo(nombre="Esqueleto", vida_maxima=80, ataque=10, defensa=5, xp_otorgada=25, monedas_otorgadas=8),
                Enemigo(nombre="Goblin", vida_maxima=60, ataque=8, defensa=3, xp_otorgada=20, monedas_otorgadas=6),
                Enemigo(nombre="Lobo", vida_maxima=100, ataque=12, defensa=4, xp_otorgada=30, monedas_otorgadas=10),
                Enemigo(nombre="Jefe Troll", vida_maxima=300, ataque=20, defensa=10, xp_otorgada=100, monedas_otorgadas=50, es_jefe=True),
                Enemigo(nombre="Jefe Dragon", vida_maxima=500, ataque=30, defensa=15, xp_otorgada=200, monedas_otorgadas=100, es_jefe=True),
            ]
            db.add_all(enemigos)
            db.commit()
            logger.info("Enemigos creados: Slime, Esqueleto, Goblin, Lobo, Troll, Dragon")

        # ── 4. Items ───────────────────────────────────────────────
        if not db.query(Item).first():
            items = [
                Item(nombre="Espada de Madera", tipo=TipoItem.ARMA, bono_fuerza=3, precio_monedas=50, rareza=Rareza.COMUN),
                Item(nombre="Espada de Hierro", tipo=TipoItem.ARMA, bono_fuerza=8, precio_monedas=200, rareza=Rareza.RARO),
                Item(nombre="Espada Legendaria", tipo=TipoItem.ARMA, bono_fuerza=20, bono_velocidad=5, precio_monedas=1000, rareza=Rareza.LEGENDARIO),
                Item(nombre="Escudo de Cuero", tipo=TipoItem.ARMADURA, bono_defensa=3, precio_monedas=40, rareza=Rareza.COMUN),
                Item(nombre="Armadura de Placas", tipo=TipoItem.ARMADURA, bono_defensa=10, bono_fuerza=2, precio_monedas=300, rareza=Rareza.RARO),
                Item(nombre="Anillo de Velocidad", tipo=TipoItem.MASCOTA, bono_velocidad=5, precio_monedas=150, rareza=Rareza.EPICO),
                Item(nombre="Pocion de Vida", tipo=TipoItem.CONSUMIBLE, precio_monedas=25, rareza=Rareza.COMUN),
                Item(nombre="Pocion de Fuerza", tipo=TipoItem.CONSUMIBLE, bono_fuerza=5, precio_monedas=30, rareza=Rareza.COMUN),
            ]
            db.add_all(items)
            db.commit()
            logger.info("Items: 8 items creados")

        # ── 5. Mazmorras ──────────────────────────────────────────
        if not db.query(Mazmorra).first():
            from app.models.mazmorra import Dificultad

            slime = db.query(Enemigo).filter(Enemigo.nombre == "Slime").first()
            esqueleto = db.query(Enemigo).filter(Enemigo.nombre == "Esqueleto").first()
            goblin = db.query(Enemigo).filter(Enemigo.nombre == "Goblin").first()
            lobo = db.query(Enemigo).filter(Enemigo.nombre == "Lobo").first()
            troll = db.query(Enemigo).filter(Enemigo.nombre == "Jefe Troll").first()
            dragon = db.query(Enemigo).filter(Enemigo.nombre == "Jefe Dragon").first()

            mazmorras_data = [
                Mazmorra(
                    nombre="Mazmorra de los Slimes",
                    fecha_disponible=date.today(),
                    numero_pisos=3,
                    dificultad=Dificultad.FACIL,
                ),
                Mazmorra(
                    nombre="Bosque Oscuro",
                    fecha_disponible=date.today() + timedelta(days=1),
                    numero_pisos=5,
                    dificultad=Dificultad.MEDIA,
                ),
                Mazmorra(
                    nombre="Cima del Dragon",
                    fecha_disponible=date.today() + timedelta(days=2),
                    numero_pisos=7,
                    dificultad=Dificultad.DIFICIL,
                ),
            ]
            db.add_all(mazmorras_data)
            db.commit()
            logger.info("Mazmorras: 3 mazmorras creadas")

            # Crear pisos para cada mazmorra
            db.refresh(mazmorras_data[0])
            pisos_facil = [
                PisoMazmorra(mazmorra_id=mazmorras_data[0].id, numero_piso=1, ejercicios_requeridos={"Sentadilla": 10}, enemigo_id=slime.id if slime else None),
                PisoMazmorra(mazmorra_id=mazmorras_data[0].id, numero_piso=2, ejercicios_requeridos={"Flexion": 10, "Sentadilla": 5}, enemigo_id=goblin.id if goblin else None),
                PisoMazmorra(mazmorra_id=mazmorras_data[0].id, numero_piso=3, ejercicios_requeridos={"Burpee": 5}, enemigo_id=troll.id if troll else None),
            ]
            db.add_all(pisos_facil)
            db.commit()
            logger.info("Pisos: Mazmorra de los Slimes con 3 pisos")

            db.refresh(mazmorras_data[1])
            pisos_media = [
                PisoMazmorra(mazmorra_id=mazmorras_data[1].id, numero_piso=1, ejercicios_requeridos={"Sentadilla": 15, "Jumping Jack": 10}, enemigo_id=esqueleto.id if esqueleto else None),
                PisoMazmorra(mazmorra_id=mazmorras_data[1].id, numero_piso=2, ejercicios_requeridos={"Plancha": 30, "Flexion": 15}, enemigo_id=lobo.id if lobo else None),
                PisoMazmorra(mazmorra_id=mazmorras_data[1].id, numero_piso=3, ejercicios_requeridos={"Abdominal": 20, "Sentadilla": 20}, enemigo_id=esqueleto.id if esqueleto else None),
                PisoMazmorra(mazmorra_id=mazmorras_data[1].id, numero_piso=4, ejercicios_requeridos={"Burpee": 10, "Jumping Jack": 20}, enemigo_id=lobo.id if lobo else None),
                PisoMazmorra(mazmorra_id=mazmorras_data[1].id, numero_piso=5, ejercicios_requeridos={"Flexion": 25, "Plancha": 45}, enemigo_id=troll.id if troll else None),
            ]
            db.add_all(pisos_media)
            db.commit()
            logger.info("Pisos: Bosque Oscuro con 5 pisos")

            db.refresh(mazmorras_data[2])
            pisos_dificil = [
                PisoMazmorra(mazmorra_id=mazmorras_data[2].id, numero_piso=1, ejercicios_requeridos={"Sentadilla": 25, "Jumping Jack": 20, "Flexion": 15}),
                PisoMazmorra(mazmorra_id=mazmorras_data[2].id, numero_piso=2, ejercicios_requeridos={"Burpee": 15, "Plancha": 60}, enemigo_id=esqueleto.id if esqueleto else None),
                PisoMazmorra(mazmorra_id=mazmorras_data[2].id, numero_piso=3, ejercicios_requeridos={"Abdominal": 30, "Sentadilla": 30}, enemigo_id=lobo.id if lobo else None),
                PisoMazmorra(mazmorra_id=mazmorras_data[2].id, numero_piso=4, ejercicios_requeridos={"Flexion": 30, "Burpee": 20, "Jumping Jack": 30}, enemigo_id=lobo.id if lobo else None),
                PisoMazmorra(mazmorra_id=mazmorras_data[2].id, numero_piso=5, ejercicios_requeridos={"Plancha": 90, "Abdominal": 40}, enemigo_id=troll.id if troll else None),
                PisoMazmorra(mazmorra_id=mazmorras_data[2].id, numero_piso=6, ejercicios_requeridos={"Sentadilla": 40, "Flexion": 40, "Burpee": 25}, enemigo_id=troll.id if troll else None),
                PisoMazmorra(mazmorra_id=mazmorras_data[2].id, numero_piso=7, ejercicios_requeridos={"Sentadilla": 50, "Flexion": 50, "Burpee": 30}, enemigo_id=dragon.id if dragon else None),
            ]
            db.add_all(pisos_dificil)
            db.commit()
            logger.info("Pisos: Cima del Dragon con 7 pisos")

        # ── 6. Misiones ────────────────────────────────────────────
        if not db.query(Mision).first():
            misiones = [
                Mision(nombre="Primeros Pasos", descripcion="Haz 10 sentadillas", objetivo={"sentadilla": 10}, recompensa_xp=50, recompensa_monedas=20),
                Mision(nombre="Calentamiento", descripcion="20 repeticiones de cualquier ejercicio", objetivo={"repeticiones": 20}, recompensa_xp=100, recompensa_monedas=30),
                Mision(nombre="Cazador de Slimes", descripcion="Derrota 3 slimes", objetivo={"enemigos_derrotados": 3}, recompensa_xp=150, recompensa_monedas=50),
                Mision(nombre="Ejercicio Completo", descripcion="Haz 5 burpees", objetivo={"burpee": 5}, recompensa_xp=80, recompensa_monedas=25),
                Mision(nombre="Rutina Diaria", descripcion="Haz 30 flexiones", objetivo={"flexion": 30}, recompensa_xp=200, recompensa_monedas=60),
                Mision(nombre="Maestro de la Plancha", descripcion="60 segundos de plancha", objetivo={"plancha": 60}, recompensa_xp=120, recompensa_monedas=40),
            ]
            db.add_all(misiones)
            db.commit()
            logger.info("Misiones: 6 misiones iniciales")

        # ── 6. Logros ──────────────────────────────────────────────
        if not db.query(Logro).first():
            logros = [
                Logro(nombre="Primer Ejercicio", descripcion="Completa tu primer entrenamiento", condicion={"tipo": "entrenamientos", "cantidad": 1}),
                Logro(nombre="Dedicado", descripcion="Completa 10 entrenamientos", condicion={"tipo": "entrenamientos", "cantidad": 10}),
                Logro(nombre="100 Repeticiones", descripcion="Acumula 100 repeticiones", condicion={"tipo": "repeticiones", "cantidad": 100}),
                Logro(nombre="1000 Repeticiones", descripcion="Acumula 1000 repeticiones", condicion={"tipo": "repeticiones", "cantidad": 1000}),
                Logro(nombre="Cazador", descripcion="Derrota 10 enemigos", condicion={"tipo": "enemigos_derrotados", "cantidad": 10}),
                Logro(nombre="Racha de 7 Dias", descripcion="Entrena 7 dias consecutivos", condicion={"tipo": "racha", "cantidad": 7}),
                Logro(nombre="Fuerza Bruta", descripcion="Alcanza el nivel 5", condicion={"tipo": "nivel", "cantidad": 5}),
                Logro(nombre="Leyenda", descripcion="Alcanza el nivel 10", condicion={"tipo": "nivel", "cantidad": 10}),
            ]
            db.add_all(logros)
            db.commit()
            logger.info("Logros: 8 logros")

        # ── 7. Usuarios ────────────────────────────────────────────
        admin = db.query(Usuario).filter(Usuario.email == "admin@fitquest.com").first()
        if not admin:
            admin = Usuario(
                nombre_usuario="admin", email="admin@fitquest.com",
                password_hash=hash_password("admin123"), rol="admin",
                nivel=10, experiencia=500, monedas=9999,
                fuerza=50, defensa=50, velocidad=50,
                vida_actual=200, vida_maxima=200, energia_actual=150, energia_maxima=150,
            )
            db.add(admin)
            db.commit()
            logger.info("Admin creado: admin@fitquest.com")

        user = db.query(Usuario).filter(Usuario.email == "usuario@fitquest.com").first()
        if not user:
            user = Usuario(
                nombre_usuario="jugador1", email="usuario@fitquest.com",
                password_hash=hash_password("usuario123"), rol="usuario",
                nivel=1, experiencia=0, monedas=100,
                fuerza=10, defensa=10, velocidad=10,
            )
            db.add(user)
            db.commit()
            logger.info("Usuario creado: usuario@fitquest.com")

        logger.info("Seed completado exitosamente!")
        logger.info("Admin: admin@fitquest.com / admin123")
        logger.info("Usuario: usuario@fitquest.com / usuario123")

    except Exception as e:
        db.rollback()
        logger.error("Seed fallo: %s", e)
        raise
    finally:
        db.close()


if __name__ == "__main__":
    setup_logging()
    seed()
