# FitQuest / GymRPG 🏋️‍♂️⚔️

Backend gamificado de ejercicios — convierte tus entrenamientos en un RPG.

## Stack

- **Framework:** FastAPI
- **Lenguaje:** Python 3.11+
- **Base de datos:** MySQL 8
- **ORM:** SQLAlchemy 2.0 + Alembic
- **Autenticación:** JWT (access + refresh token)
- **Validación:** Pydantic v2

## Estructura del proyecto

```
app/
├── main.py              # Punto de entrada FastAPI
├── core/                # Config, seguridad, BD, excepciones
├── models/              # SQLAlchemy ORM (entidades)
├── schemas/             # Pydantic (DTOs)
├── repositories/        # Acceso a datos
├── services/            # Lógica de negocio (pendiente)
├── routers/             # Endpoints (pendiente)
├── clients/             # Integraciones externas
└── dependencies.py      # Dependencias FastAPI (get_db, get_current_user)
```

## Setup

```bash
# 1. Crear entorno virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Configurar .env (copiar desde .env.example)
cp .env.example .env

# 4. Ejecutar migraciones
alembic upgrade head

# 5. Iniciar servidor
py -m uvicorn app.main:app --reload
```

## Documentación de la API

- Swagger: http://localhost:8000/docs
- Redoc: http://localhost:8000/redoc
