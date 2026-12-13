# API REST — Clínica SPA

Flask + SQLite. Se prueba con **ThunderClient** (extensión de VS Code) o con el propio frontend.

## Arranque

```bash
cd backend
python3 -m pip install -r requirements.txt
python3 seed_usuarios.py     # crea la tabla usuario y las cuentas de prueba
python3 seed_datos.py        # catálogos y clientes de ejemplo
python3 seed_demo.py         # venta + citas de ejemplo para los reportes
python3 app.py               # http://127.0.0.1:5000
```

`app.py` sirve también `../frontend`, así que abre `http://127.0.0.1:5000/` para usar la web.

## Autenticación y CSRF

La API usa una **cookie de sesión firmada** (`SECRET_KEY` en `config.py`). Después de hacer login, ThunderClient conserva la cookie y las siguientes peticiones ya están autenticadas.

Las peticiones que **escriben** (`POST`, `PUT`, `PATCH`, `DELETE`) necesitan además la cabecera `X-CSRF-Token` con el token que devuelven `POST /api/auth/login` y `GET /api/auth/me`:

```
X-CSRF-Token: <csrf_token>
```

El frontend lo guarda en `sessionStorage` y `js/api.js` lo añade solo. Sin el token, el servidor responde `403`.

| Código | Significado |
|---|---|
| 200 | correcto |
| 201 | creado |
| 400 | validación fallida (devuelve `campos` con el detalle) |
| 401 | sin sesión |
| 403 | sesión válida pero rol insuficiente, o CSRF inválido |
| 404 | no existe |
| 409 | conflicto (duplicado o dependencias) |
| 429 | demasiados intentos de login |

## Endpoints

### Sesión

| Método | URL | Body | Resultado |
|---|---|---|---|
| POST | `/api/auth/login` | `{"username":"marco","password":"marco123"}` | `200` + `{usuario, rol, csrf_token}` |
| POST | `/api/auth/logout` | — | limpia la sesión |
| GET | `/api/auth/me` | — | `{usuario, rol, csrf_token}` o `401` |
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

### Catálogos para selects y autocompletado

Lectura para cualquier usuario autenticado. `?q=` filtra por nombre/DNI donde aplica.

| Método | URL | Devuelve |
|---|---|---|
| GET | `/api/catalogos/clientes` | `{id, texto, dni}` |
| GET | `/api/catalogos/tratamientos` | `{id, texto, precio, duracionMinutos, categoria}` |
| GET | `/api/catalogos/paquetes` | `{id, texto, precio, duracionTotalMinutos}` |
| GET | `/api/catalogos/ventas` | ventas con datos del cliente y paquete |
| GET | `/api/catalogos/materiales` | materiales |
| GET | `/api/catalogos/categorias` | categorías |
| GET | `/api/catalogos/distritos` | distritos |
| GET | `/api/catalogos/areas` | áreas |

### Catálogos de administración (CRUD)

Lectura para cualquier usuario autenticado; escritura **solo administrador** y con CSRF. Los `<id>` son los nombres reales de la clave primaria de cada tabla.

| Recurso | Base | Clave |
|---|---|---|
| Áreas | `/api/areas` | `idarea` |
| Categorías | `/api/categorias` | `codCategoria` |
| Distritos | `/api/distritos` | `codDistrito` |
| Materiales | `/api/materiales` | `idmaterial` |
| Personal | `/api/personal` | `idEmpleado` |
| Tratamientos | `/api/tratamientos` | `idtratamiento` |
| Paquetes | `/api/paquetes` | `idpaquete` |

Cada recurso soporta `GET` (lista), `GET /<id>`, `POST`, `PUT /<id>` y `DELETE /<id>`.

Bodies de ejemplo:

```json
{"nombreArea": "Spa", "cantPersonalFijo": 3}
{"nombreCategoria": "Facial"}
{"nombreDistrito": "Miraflores"}
{"nombreMaterial": "Aceite Esencial", "unidad": "ml", "stock": 1000, "precioUnidad": 2.5}
{"nombreEmpleado": "Ana Pérez", "especialidad": "Masajista", "horasSemanales": 40,
 "dni": "12345678901", "telefono": "76543210", "direccion": "Av. Lima 123",
 "area_idarea": 1, "distrito_codDistrito": 1, "tipoEmpleado": "fijo"}
```

Tratamiento (el `precio` lo calculan los triggers según los materiales; se envía `0` y se ignora):

```json
{
  "nombreTratamiento": "Masaje Relajante",
  "descripcion": "Masaje con aceites",
  "duracionMinutos": 60,
  "frecuenciaMensual": 2,
  "categoria_codCategoria": 1,
  "materiales": [{"idmaterial": 1, "cantidadNecesaria": 50}],
  "personal": [1, 4]
}
```

Paquete (precio y duración se calculan sumando sus tratamientos):

```json
{
  "nombrePaquete": "Spa Relax",
  "descripcion": "Masaje + facial",
  "tratamientos": [1, 2]
}
```

Reglas de validación destacadas:

- Nombres únicos → `409` si se duplica.
- `personal` solo admite `tipoEmpleado` `fijo` o `suplente`; el personal fijo respeta `cantPersonalFijo` del área (`409` si se supera).
- Tratamientos: solo se puede asignar **personal fijo**; no se repiten materiales ni empleados.
- `DELETE` con dependencias (tratamiento en paquete/cita, área/categoría/distrito/material/personal con dependencias) → `409`.

### Citas

| Método | URL | Observaciones |
|---|---|---|
| GET | `/api/citas` | todas, con nombre de cliente, tratamiento y paquete |
| GET | `/api/citas/<id>` | `404` si no existe |
| POST | `/api/citas` | **solo individuales**; rechaza `idventa_paquete` |
| PUT | `/api/citas/<id>` | estados y agenda; en citas de paquete conserva venta y tratamiento |
| DELETE | `/api/citas/<id>` | **solo administrador**; borra también `material_cita` y asignaciones |

Estados válidos: `planificada`, `realizada`, `cancelada`, `no_asistio`.

Body de creación (cita individual):

```json
{
  "cliente_idcliente": 1,
  "tratamiento_idtratamiento": 1,
  "fecha": "2026-12-20",
  "horaCita": "2026-12-20T10:00",
  "precioRegistrado": 0,
  "estado": "planificada",
  "observaciones": null,
  "idventa_paquete": null
}
```

Reglas:

- Una cita de paquete **no** se crea desde aquí (`400`). Las crea la venta del paquete.
- Al pasar a `realizada` una cita individual se descuenta stock y se registra `material_cita`; al revertir se devuelve.
- En una cita de paquete, `idventa_paquete` y `tratamiento_idtratamiento` no cambian desde este endpoint.

### Ventas de paquete (relación m:n)

| Método | URL | Observaciones |
|---|---|---|
| GET | `/api/venta_paquete` | ventas con cliente y paquete |
| GET | `/api/venta_paquete/<id>` | `404` si no existe |
| POST | `/api/venta_paquete` | descuenta stock y genera N citas planificadas |
| PUT | `/api/venta_paquete/<id>` | acepta campos parciales |
| DELETE | `/api/venta_paquete/<id>` | **solo administrador**; borra sus citas y dependencias |

Body:

```json
{
  "fechaCompra": "2026-12-13",
  "fechaInicio": "2026-12-13",
  "fechaFin": "2026-12-20",
  "precioVenta": 0,
  "cliente_idcliente": 1,
  "paquete_idpaquete": 1
}
```

El `precioVenta` se toma del paquete si se envía `0`. La venta es atómica: o se crea con sus citas, o no se crea nada.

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

`POST /api/notificaciones/correo` (requiere CSRF)

```json
{
  "destinatario": "cliente@example.com",
  "asunto": "Reporte Clínica SPA",
  "mensaje": "Adjuntamos su reporte.",
  "reporte": "ingresos",
  "parametros": {"anio": 2026, "mes": 12}
}
```

- `reporte` y `parametros` son **opcionales**: si se indican, el backend genera el PDF con esos filtros y lo adjunta al correo.
- Con `SMTP_HOST` (y opcionalmente `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_FROM`) envía de verdad por SMTP.
- Sin esas variables, responde `{"enviado": false, "simulado": true}` para poder hacer la demo sin credenciales.

## Pruebas recomendadas en ThunderClient

1. Login con `marco/marco123` → `200` + `csrf_token`.
2. `GET /api/clientes` → `200` con los clientes de `SPA.db`.
3. `POST /api/clientes` con `"dni": "123"` → `400` + `campos.dni`.
4. `POST /api/areas` sin `X-CSRF-Token` → `403`; con el token → `201`.
5. `POST /api/citas` con `idventa_paquete` → `400` (las crea Ventas).
6. `GET /api/reportes/top` → `200`; `GET /api/reportes/top/pdf` → PDF.
7. Login con `dependiente/dep123` y `DELETE /api/clientes/1` → `403`.
8. `GET /api/no-existe` → `404` en JSON; `GET /no-existe` → página HTML 404.

## Notas de implementación

- `db.py` abre una conexión por petición en `flask.g`, usa `sqlite3.Row` y activa `PRAGMA foreign_keys = ON`.
- `pdf.py` genera un PDF de una página con Helvetica (Latin-1); máximo 35 filas por archivo.
- `routes/reportes.py` reutiliza `modelos/reportes.py` mediante un adaptador: la lógica SQL de la BD de Marco no se duplicó. `generar_pdf_reporte(clave, parametros)` también lo usa el correo.
- `routes/auth.py` incluye CSRF (`secretos` + `compare_digest`) y un límite de 5 intentos de login por minuto y por IP.
- Las contraseñas se guardan con `werkzeug.security.generate_password_hash`, nunca en texto plano.
