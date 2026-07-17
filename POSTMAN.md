# 🎮 FitQuest API - Guía de Pruebas en Postman

## 📌 Configuración Inicial en Postman

### 1. Crear una Colección
1. Abre Postman → **Collections** → **New Collection**
2. Nombre: `FitQuest API`
3. Ve a la pestaña **Variables** y agrega:

| Variable | Initial Value | Current Value |
|----------|--------------|---------------|
| `base_url` | `http://127.0.0.1:8001` | `http://127.0.0.1:8001` |
| `access_token` | *(vacío)* | *(se llena automáticamente)* |

### 2. Configurar Header Global (OPCIONAL)
En la pestaña **Headers** de la colección, puedes agregar:
```
Authorization: Bearer {{access_token}}
```
Esto aplicará el header a TODAS las requests de la colección.
> ⚠️ **Importante**: Algunos endpoints públicos (health, login, registro) NO deben llevar este header global. Para esos, **desmarca el header** en el request individual.

### 3. Script de Autollenado del Token
En el request **POST /auth/login**, ve a la pestaña **Tests** y pega:
```javascript
const data = pm.response.json();
if (data.access_token) {
    pm.collectionVariables.set("access_token", data.access_token);
    console.log("✅ Token guardado:", data.access_token);
}
```

---

## 📋 ENDPOINTS COMPLETOS

---

## 🏥 1. Health Check

```
GET {{base_url}}/health
```

📌 **Headers**: No requiere
📌 **Auth**: No requiere

✅ **Response 200:**
```json
{
    "status": "ok",
    "version": "1.0.0"
}
```

---

## 🗝️ 2. Autenticación

### 2.1 Registro de nuevo usuario
```
POST {{base_url}}/auth/registro
```

📌 **Headers**:
```
Content-Type: application/json
```
📌 **Auth**: No requiere

📌 **Body** (raw JSON):
```json
{
    "nombre_usuario": "nuevo_jugador",
    "email": "nuevo@correo.com",
    "password": "password123"
}
```

✅ **Response 201:**
```json
{
    "access_token": "eyJhbGciOiJIUzI1NiIs...",
    "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
    "token_type": "bearer"
}
```

---

### 2.2 Login (obtener token)
```
POST {{base_url}}/auth/login
```

📌 **Headers**:
```
Content-Type: application/json
```
📌 **Auth**: No requiere

📌 **Body** (raw JSON):
```json
{
    "email": "admin@fitquest.com",
    "password": "admin123"
}
```

✅ **Response 200:**
```json
{
    "access_token": "eyJhbGciOiJIUzI1NiIs...",
    "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
    "token_type": "bearer"
}
```

📌 **Script Postman (pestaña Tests)** — Autollenado del token:
```javascript
const data = pm.response.json();
if (data.access_token) {
    pm.collectionVariables.set("access_token", data.access_token);
}
```

---

### 2.3 Obtener usuario actual (verificar autenticación)
```
GET {{base_url}}/auth/me
```

📌 **Headers**: ⚠️ **OBLIGATORIO**
```
Authorization: Bearer {{access_token}}
```

✅ **Response 200 (autenticado):**
```json
{
    "id": 1,
    "nombre_usuario": "admin",
    "email": "admin@fitquest.com",
    "rol": "admin"
}
```

❌ **Response 401 (sin token):**
```json
{
    "detail": "Header Authorization requerido. Use: Bearer <token>"
}
```

❌ **Response 401 (token inválido/expirado):**
```json
{
    "detail": "Token inválido o expirado"
}
```

---

### 2.4 Refresh token
```
POST {{base_url}}/auth/refresh
```

📌 **Headers**:
```
Content-Type: application/json
```

📌 **Body** (raw JSON):
```json
{
    "refresh_token": "{{access_token}}"
}
```

✅ **Response 200:**
```json
{
    "access_token": "eyJhbGciOiJIUzI1NiIs...",
    "refresh_token": null,
    "token_type": "bearer"
}
```

📌 **Script Postman (pestaña Tests):**
```javascript
const data = pm.response.json();
if (data.access_token) {
    pm.collectionVariables.set("access_token", data.access_token);
}
```

---

## 👤 3. Usuarios

> ⚠️ **Todos los endpoints de usuario requieren**: `Authorization: Bearer {{access_token}}`

### 3.1 Obtener perfil
```
GET {{base_url}}/usuarios/perfil
```

📌 **Headers**:
```
Authorization: Bearer {{access_token}}
```

✅ **Response 200:**
```json
{
    "id": 1,
    "nombre_usuario": "admin",
    "email": "admin@fitquest.com",
    "rol": "admin",
    "nivel": 10,
    "experiencia": 500,
    "monedas": 9999,
    "vida_actual": 200,
    "fuerza": 50,
    "defensa": 50,
    "velocidad": 50,
    "personaje_nombre": null
}
```

---

### 3.2 Actualizar perfil
```
PUT {{base_url}}/usuarios/perfil
```

📌 **Headers**:
```
Authorization: Bearer {{access_token}}
Content-Type: application/json
```

📌 **Body** (raw JSON):
```json
{
    "nombre_usuario": "nuevo_nombre"
}
```

✅ **Response 200:**
```json
{
    "id": 1,
    "nombre_usuario": "nuevo_nombre",
    "email": "admin@fitquest.com",
    ...
}
```

---

### 3.3 Seleccionar personaje (clase)
```
PUT {{base_url}}/usuarios/personaje?personaje_id=1
```

📌 **Headers**:
```
Authorization: Bearer {{access_token}}
```

📌 **Query Params**: `personaje_id` = `1`

---

### 3.4 Obtener estadísticas
```
GET {{base_url}}/usuarios/estadisticas
```

📌 **Headers**:
```
Authorization: Bearer {{access_token}}
```

✅ **Response 200:**
```json
{
    "total_entrenamientos": 0,
    "total_repeticiones": 0,
    "total_xp_ganada": 0,
    "total_monedas_ganadas": 0,
    "enemigos_derrotados": 0,
    "misiones_completadas": 0,
    "logros_obtenidos": 0,
    "racha_dias": 0
}
```

---

### 3.5 Historial de entrenamientos
```
GET {{base_url}}/usuarios/historial?skip=0&limit=10
```

📌 **Headers**:
```
Authorization: Bearer {{access_token}}
```

📌 **Query Params**:
- `skip` = `0` (registros a saltar)
- `limit` = `10` (máximo 100)

---

## ⚔️ 4. Combate

### 4.1 Iniciar combate
```
POST {{base_url}}/combate/iniciar
```

📌 **Headers**:
```
Authorization: Bearer {{access_token}}
Content-Type: application/json
```

📌 **Body** (raw JSON):
```json
{
    "enemigo_id": 1
}
```

✅ **Response 201:**
```json
{
    "enemigo_id": 1,
    "enemigo_nombre": "Slime",
    "vida_maxima": 30,
    "vida_actual": 30,
    ...
}
```

---

### 4.2 Ver estado del combate
```
GET {{base_url}}/combate/estado
```

📌 **Headers**:
```
Authorization: Bearer {{access_token}}
```

✅ **Response 200 (combate activo):**
```json
{
    "enemigo_id": 1,
    "enemigo_nombre": "Slime",
    "vida_actual": 20,
    "vida_maxima": 30,
    ...
}
```

✅ **Response 200 (sin combate activo):** `null`

---

## 🏋️ 5. Entrenamientos

### 5.1 Registrar repetición (daño al enemigo)
```
POST {{base_url}}/entrenamientos/repeticion
```

📌 **Headers**:
```
Authorization: Bearer {{access_token}}
Content-Type: application/json
```

📌 **Body**:
```json
{
    "ejercicio_id": 1,
    "repeticiones": 10
}
```

✅ **Response 200:**
```json
{
    "danio_inflingido": 30,
    "critico": false,
    "enemigo_derrotado": false,
    "xp_ganada": 10,
    "monedas_ganadas": 2
}
```

---

### 5.2 Finalizar entrenamiento
```
POST {{base_url}}/entrenamientos/finalizar
```

📌 **Headers**:
```
Authorization: Bearer {{access_token}}
Content-Type: application/json
```

📌 **Body**:
```json
{
    "duracion_segundos": 1800
}
```

✅ **Response 200:**
```json
{
    "id": 1,
    "duracion_segundos": 1800,
    "repeticiones_totales": 10,
    "xp_ganada": 50,
    "monedas_ganadas": 5,
    ...
}
```

---

## 🎒 6. Inventario

### 6.1 Ver inventario
```
GET {{base_url}}/inventario
```

📌 **Headers**:
```
Authorization: Bearer {{access_token}}
```

✅ **Response 200:**
```json
[]
```

---

### 6.2 Equipar item
```
POST {{base_url}}/inventario/equipar/1
```

📌 **Headers**:
```
Authorization: Bearer {{access_token}}
```

---

## 🏪 7. Tienda

### 7.1 Ver tienda
```
GET {{base_url}}/tienda
```

📌 **Headers**:
```
Authorization: Bearer {{access_token}}
```

---

### 7.2 Comprar item
```
POST {{base_url}}/tienda/comprar/1
```

📌 **Headers**:
```
Authorization: Bearer {{access_token}}
```

---

## 📜 8. Misiones

### 8.1 Ver misiones del usuario
```
GET {{base_url}}/misiones
```

📌 **Headers**:
```
Authorization: Bearer {{access_token}}
```

---

### 8.2 Ver misiones activas (públicas)
```
GET {{base_url}}/misiones/activas
```

📌 **Auth**: No requiere token

✅ **Response 200:**
```json
[
    {
        "id": 1,
        "nombre": "Primeros Pasos",
        "descripcion": "Haz 10 sentadillas para empezar tu aventura"
    }
]
```

---

### 8.3 Reclamar recompensa de misión
```
POST {{base_url}}/misiones/{mision_id}/reclamar
```

📌 **Headers**:
```
Authorization: Bearer {{access_token}}
```

Ejemplo: `POST {{base_url}}/misiones/1/reclamar`

---

## 🏆 9. Logros

### 9.1 Todos los logros (públicos)
```
GET {{base_url}}/logros
```

📌 **Auth**: No requiere token

✅ **Response 200:**
```json
[
    {
        "id": 1,
        "nombre": "Primer Ejercicio",
        "descripcion": "Completa tu primer entrenamiento",
        "condicion": {"tipo": "entrenamientos", "cantidad": 1}
    }
]
```

---

### 9.2 Logros del usuario
```
GET {{base_url}}/logros/usuario
```

📌 **Headers**:
```
Authorization: Bearer {{access_token}}
```

---

## 📊 10. Ranking

### 10.1 Ranking por nivel
```
GET {{base_url}}/ranking?tipo=nivel&limite=10
```

📌 **Auth**: No requiere token

✅ **Response 200:**
```json
[
    {
        "posicion": 1,
        "nombre_usuario": "admin",
        "nivel": 10,
        "experiencia": 500,
        "total_repeticiones": null
    }
]
```

---

### 10.2 Ranking por XP
```
GET {{base_url}}/ranking?tipo=xp&limite=10
```

---

### 10.3 Ranking por repeticiones
```
GET {{base_url}}/ranking?tipo=repeticiones&limite=10
```

---

## ⛰️ 11. Mazmorras

### 11.1 Mazmorra diaria
```
GET {{base_url}}/mazmorras/diaria
```

📌 **Headers**:
```
Authorization: Bearer {{access_token}}
```

---

### 11.2 Pisos de mazmorra
```
GET {{base_url}}/mazmorras/1/pisos
```

📌 **Headers**:
```
Authorization: Bearer {{access_token}}
```

---

### 11.3 Avanzar piso
```
POST {{base_url}}/mazmorras/1/avanzar?piso_actual=1
```

📌 **Headers**:
```
Authorization: Bearer {{access_token}}
```

---

## 🔐 12. Admin (solo para usuarios con rol "admin")

> ⚠️ **Todos los endpoints admin requieren:**
> - Header: `Authorization: Bearer {{access_token}}`
> - El usuario debe tener `rol: "admin"`

### 12.1 Listar usuarios
```
GET {{base_url}}/admin/usuarios
```

### 12.2 Listar ejercicios
```
GET {{base_url}}/admin/ejercicios
```

### 12.3 Crear ejercicio
```
POST {{base_url}}/admin/ejercicios?nombre=Correr&tipo_efecto=daño_fisico&valor_base=10
```

### 12.4 Listar enemigos
```
GET {{base_url}}/admin/enemigos
```

### 12.5 Crear enemigo
```
POST {{base_url}}/admin/enemigos?nombre=Ghost&vida_maxima=40&ataque=15&defensa=1
```

### 12.6 Listar personajes
```
GET {{base_url}}/admin/personajes
```

### 12.7 Listar items
```
GET {{base_url}}/admin/items
```

### 12.8 Listar misiones
```
GET {{base_url}}/admin/misiones
```

### 12.9 Listar logros
```
GET {{base_url}}/admin/logros
```

### 12.10 Reportes
```
GET {{base_url}}/admin/reportes
```

✅ **Response 200:**
```json
{
    "total_usuarios": 3,
    "total_ejercicios": 5,
    "total_enemigos": 5,
    ...
}
```

---

## 🎯 Flujo Completo de Prueba

```
Paso 1:  GET  /health                          → Verificar servidor
Paso 2:  POST /auth/login                      → Obtener token (admin@fitquest.com / admin123)
         📌 El token se autoguarda en {{access_token}}
Paso 3:  GET  /auth/me                         → Verificar que el token funciona
Paso 4:  PUT  /usuarios/personaje?personaje_id=1 → Elegir clase Guerrero
Paso 5:  POST /combate/iniciar                 → Empezar pelea con Slime (id=1)
Paso 6:  GET  /combate/estado                  → Ver enemigo
Paso 7:  POST /entrenamientos/repeticion       → Hacer 10 sentadillas (ejercicio_id=1)
Paso 8:  POST /entrenamientos/repeticion       → Hacer 5 burpees (ejercicio_id=3) para críticos
Paso 9:  GET  /combate/estado                  → Ver vida restante del enemigo
Paso 10: POST /entrenamientos/finalizar        → Cerrar sesión (duracion_segundos=1200)
Paso 11: GET  /usuarios/estadisticas           → Ver XP ganada
Paso 12: GET  /ranking?tipo=nivel              → Ver ranking
```

---

## ❓ Troubleshooting

| Problema | Causa | Solución |
|----------|-------|----------|
| `"Header Authorization requerido"` | No se envió el token | Agrega `Authorization: Bearer {{access_token}}` en **Headers** |
| `"Token inválido o expirado"` | Token expirado (30 min) | Haz `POST /auth/login` otra vez para renovarlo |
| `"Credenciales inválidas"` | Email o password incorrectos | Usa `admin@fitquest.com` / `admin123` |
| `"Se requieren permisos de administrador"` | Usuario no es admin | Usa la cuenta admin@fitquest.com |
| Error de conexión | Servidor no iniciado | Ejecuta `py -m uvicorn app.main:app --host 127.0.0.1 --port 8001` |
