- **Apellidos:** Pacheco García
- **Nombres:** Juan José
- **Paralelo:** B
- **CI:** 13755332
- **Fecha:** 01/12/2026

# Práctica 3 – Autenticación y autorización con JWT en Flask
Programación Web III – UMSA, Carrera de Informática.

API REST de estudiantes (CRUD) protegida con JWT y roles.

| Rol | Permisos |
|---|---|
| Sin token | GET |
| editor | GET, POST, PUT |
| admin | GET, POST, PUT, DELETE |

## Pasos de ejecución
1. Crear entorno virtual e instalar dependencias:
   ```
   python -m venv venv
   venv\Scripts\activate        # Linux/Mac: source venv/bin/activate
   pip install -r requirements.txt
   ```
2. En phpMyAdmin, crear la base `academico` e importar `academico.sql` (incluye `carreras`, `estudiantes` y `usuarios`).
3. Copiar `.env.example` a `.env` y completar `JWT_SECRET` y los datos de conexión.
4. Si se importa `academico.sql`, los usuarios de prueba ya existen. Si no, registrarlos con: `python crear_usuario.py`
5. Iniciar la API: `python app.py` (http://127.0.0.1:5000)

## Usuarios de prueba
| username | password | rol |
|---|---|---|
| admin | admin123 | admin |
| editor | editor123 | editor |

## Endpoints
| Ruta | Método | Acceso |
|---|---|---|
| `/api/login` | POST | Público |
| `/api/estudiantes` | GET | Público |
| `/api/estudiantes` | POST | editor, admin |
| `/api/estudiantes/<id>` | PUT | editor, admin |
| `/api/estudiantes/<id>` | DELETE | admin |

Login: `POST /api/login` con `{"username":"admin","password":"admin123"}` → `{"access_token": "..."}`.
Enviar el token en el encabezado `Authorization: Bearer <token>`. El token expira a los 30 minutos.

Cuerpo para POST/PUT:
```json
{"nombre":"Juan","apellido":"Pacheco","correo":"juan@correo.com","carrera_id":1}
```

Códigos: 400 (campos faltantes, correo inválido, carrera inexistente), 401 (sin token, credenciales incorrectas o token expirado), 403 (rol sin permiso), 404 (no existe), 409 (correo repetido).

## Capturas (carpeta `capturas/`)
1. GET sin token (200)
2. POST sin token (401)
3. Login admin (200)
4. Login editor (200)
5. POST con editor (201)
6. POST con correo repetido (409)
7. DELETE con editor (403)
8. PUT con editor (200)
9. DELETE con admin (200)