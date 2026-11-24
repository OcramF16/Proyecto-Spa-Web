# API REST — Clínica SPA

Flask + SQLite. Se prueba con **ThunderClient** (extensión de VS Code) o con el propio frontend.

## Arranque

```bash
cd backend
python3 -m pip install -r requirements.txt
python3 seed_usuarios.py     # crea la tabla usuario y las cuentas de prueba
python3 app.py               # http://127.0.0.1:5000
```

`app.py` sirve también `../frontend`, así que abre `http://127.0.0.1:5000/` para usar la web.

## Autenticación

La API usa una **cookie de sesión firmada** (`SECRET_KEY` en `config.py`). Después de hacer login, ThunderClient conserva la cookie y las siguientes peticiones ya están autenticadas.

| Código | Significado |
|---|---|
| 200 | correcto |
| 201 | creado |
| 400 | validación fallida (devuelve `campos` con el detalle) |
| 401 | sin sesión |
| 403 | sesión válida pero rol insuficiente |
| 404 | no existe |
| 409 | conflicto (duplicado o dependencias) |

## Endpoints

### Sesión

| Método | URL | Body | Resultado |
|---|---|---|---|
| POST | `/api/auth/login` | `{"username":"marco","password":"marco123"}` | `200` + `{usuario, rol}` |
| POST | `/api/auth/logout` | — | limpia la sesión |
| GET | `/api/auth/me` | — | `{usuario, rol}` o `401` |
| GET | `/api/health` | — | `{"ok": true}` |

### Clientes

| Método | URL | Observaciones |
|---|---|---|
| GET | `/api/clientes` | opcional `?q=texto` |
| GET | `/api/clientes/<id>` | `404` si no existe |
| POST | `/api/clientes` | valida nombre, DNI(11), teléfono y email |
| PUT | `/api/clientes/<id>` | acepta campos parciales |
| DELETE | `/api/clientes/<id>` | **solo administrador**; `409` si tiene citas/ventas |

Body:

```json
{
  "nombreCliente": "Ana Pérez",
  "dni": "12345678901",
  "telefono": "76543210",
  "email": "ana@example.com"
}
```

### Reportes

| Método | URL | Parámetros |
|---|---|---|
| GET | `/api/reportes` | lista de reportes y parámetros |
| GET | `/api/reportes/<clave>` | ver abajo |
| GET | `/api/reportes/<clave>/pdf` | descarga PDF |

Claves: `discrepancias` (anio, mes), `paquetes`, `ingresos` (anio, mes), `personal`, `top`, `historial` (idcliente, fecha_inicio, fecha_fin), `empleados` (idcliente).

Los parámetros con valores por defecto son opcionales; los de `historial` y `empleados` son obligatorios.

Ejemplo: `GET /api/reportes/ingresos?anio=2026&mes=11`

### Usuarios (solo administrador)

| Método | URL | Body |
|---|---|---|
| GET | `/api/usuarios` | — |
| GET | `/api/usuarios/<id>` | — |
| POST | `/api/usuarios` | `{"username":"nuevo","password":"secreto","rol":"dependiente"}` |
| PUT | `/api/usuarios/<id>` | campos parciales; `password` opcional |
| DELETE | `/api/usuarios/<id>` | no permite borrarse a uno mismo |

### Notificación por correo

`POST /api/notificaciones/correo`

```json
{
  "destinatario": "cliente@example.com",
  "asunto": "Reporte Clínica SPA",
  "mensaje": "Su reporte está listo."
}
```

- Con `SMTP_HOST` (y opcionalmente `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_FROM`) envía de verdad por SMTP.
- Sin esas variables, responde `{"enviado": false, "simulado": true}` para poder demo sin credenciales.

## Pruebas recomendadas en ThunderClient

1. Login con `marco/marco123` → `200`.
2. `GET /api/clientes` → `200` con los 4 clientes de `SPA.db`.
3. `POST /api/clientes` con `"dni": "123"` → `400` + `campos.dni`.
4. `GET /api/reportes/top` → `200`; `GET /api/reportes/top/pdf` → PDF.
5. Login con `dependiente/dep123` y `DELETE /api/clientes/1` → `403`.
6. `GET /api/no-existe` → `404` en JSON; `GET /no-existe` → página HTML 404.

## Notas de implementación

- `db.py` abre una conexión por petición en `flask.g`, usa `sqlite3.Row` y activa `PRAGMA foreign_keys = ON`.
- `pdf.py` genera un PDF de una página con Helvetica (Latin-1); máximo 35 filas por archivo.
- `routes/reportes.py` reutiliza `modelos/reportes.py` mediante un adaptador: la lógica SQL de la BD de Marco no se duplicó.
- Las contraseñas se guardan con `werkzeug.security.generate_password_hash`, nunca en texto plano.
