# Backend Flask - Clínica SPA

## Arrancar

```bash
cd backend
python3 -m pip install -r requirements.txt
python3 seed_usuarios.py     # crea la tabla usuario y carga las cuentas de prueba
python3 app.py               # http://127.0.0.1:5000
```

`app.py` también sirve el frontend: abre `http://127.0.0.1:5000/` y verás el login.

## Usuarios de prueba

| Usuario | Contraseña | Rol |
|---|---|---|
| marco | marco123 | administrador |
| anthony | anthony123 | administrador |
| dependiente | dep123 | dependiente |

Las contraseñas se guardan con *hash* (nunca en texto plano).

## Endpoints

| Método | URL | Qué hace | Quién puede |
|---|---|---|---|
| GET | `/api/health` | Comprobar que la API responde | todos |
| POST | `/api/auth/login` | Iniciar sesión (crea cookie) | todos |
| POST | `/api/auth/logout` | Cerrar sesión | autenticados |
| GET | `/api/auth/me` | Ver usuario/rol actual | autenticados |
| GET | `/api/clientes` | Listar (opcional `?q=texto`) | autenticados |
| GET | `/api/clientes/<id>` | Ver uno | autenticados |
| POST | `/api/clientes` | Crear | autenticados |
| PUT | `/api/clientes/<id>` | Editar | autenticados |
| DELETE | `/api/clientes/<id>` | Borrar | **solo administrador** |

Body para crear/editar:

```json
{
  "nombreCliente": "Ana Pérez",
  "dni": "12345678901",
  "telefono": "76543210",
  "email": "ana@example.com"
}
```

## Pruebas en ThunderClient

1. **Login**: `POST /api/auth/login`, body `{"username":"marco","password":"marco123"}` → `200`.
2. **Listar**: `GET /api/clientes` → `200` con el JSON de la BD.
3. **Validación**: `POST /api/clientes` con `"dni": "123"` → `400` + campo `dni`.
4. **Permisos**: haz login con `dependiente` y prueba `DELETE /api/clientes/1` → `403`.
5. **404**: `GET /api/no-existe` → `404` en JSON.

ThunderClient guarda la cookie de sesión después del login, así que no hay que pegar tokens.
