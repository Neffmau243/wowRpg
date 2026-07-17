# Auditoría de Buenas Prácticas - FitQuest Backend

## 🔴 Problemas Críticos

### 1. Routers usando Repositorios directamente
- `inventario.py` → `ItemRepository` directo, serialización manual
- `tienda.py` → `ItemRepository` directo + lógica de negocio (validar monedas, commit)
- `ranking.py` → Queries SQLAlchemy inline
- `admin.py` → CRUD completo inline con repos, sin services
- `logros.py` → Serialización manual inline

**Solución:** Crear services (`inventario_service`, `ranking_service`, `admin_service`) y mover toda la lógica allá.

### 2. Lógica de negocio en routers
- `tienda.py` valida monedas y descuenta directamente
- `admin.py` maneja CRUD y construye respuestas

### 3. get_current_user con Header(...) explosivo
Si no se manda header, da 422 de FastAPI en vez de 401 custom.

## 🟡 Problemas Menores

### 4. Schemas sin usar
- `RegistroResponse` — nunca se usa (registro devuelve TokenResponse)
- `ResultadoCombateOut` — nunca se usa

### 5. Serialización manual en routers
`mazmorras.py`, `misiones.py`, `logros.py` construyen dicts a mano.

### 6. Nombres endpoints inconsistentes
Admin.py mezcla inglés/español.

## ✅ Lo que está bien
- Separación models/repositories/schemas ✅
- Services sin self.db ni ORM mutations ✅
- Repositories encapsulan toda la BD ✅
- main.py limpio con include_router ✅
- Config con pydantic-settings ✅
- Exception handlers globales ✅
