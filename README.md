# Clínica SPA — Proyecto de Programación Web

Sistema web para la gestión de una clínica SPA: **frontend estático + API Flask + SQLite**.

## Estructura

```
frontend/   HTML, CSS y JS (Bootstrap local, sin bundler)
  pages/              vistas (clientes, citas, ventas, reportes, catálogos, ...)
  js/api.js           fetch centralizado (cookie de sesión + token CSRF)
  js/layout.js        menú, guard de sesión y botón de idioma
  js/i18n.js          diccionario ES/EN (parcial)
backend/    API Flask, scripts de BD y documentación de endpoints
  app.py              entrada de la app; también sirve ../frontend
  config.py           clave secreta y ruta de SPA.db
  db.py               conexión SQLite por petición (flask.g)
  migrate.py          crea/actualiza tablas y triggers
  seed_usuarios.py    carga usuarios con contraseñas hasheadas
  seed_datos.py       catálogos y clientes de ejemplo
  seed_demo.py        venta + citas de ejemplo para los reportes
  pdf.py              generador PDF sin dependencias externas
  routes/             auth, clientes, catalogos, catalogos_admin, citas,
                      venta_paquete, reportes, usuarios, notificaciones
  utils/correo.py     envío SMTP (o simulación en desarrollo)
  README_API.md       referencia de endpoints y pruebas en ThunderClient
AGENTS.md   memoria para sesiones de OpenCode en este repo
```

## Arrancar

```bash
cd backend
python3 -m pip install -r requirements.txt
python3 seed_usuarios.py       # idempotente: tabla usuario + 3 cuentas
python3 seed_datos.py          # catálogos y clientes de ejemplo
python3 seed_demo.py           # venta + citas para que los reportes tengan datos
python3 app.py                 # http://127.0.0.1:5000
```

Abre **http://127.0.0.1:5000/**. No hace falta abrir los HTML directamente: Flask los sirve y así el `fetch` funciona con la misma sesión (sin CORS).

`SPA.db` está en `.gitignore`: tras un clon hay que ejecutar los seeds para tener datos. `seed_demo.py` es idempotente (si ya hay ventas, no vuelve a sembrar).

### Usuarios de prueba

| Usuario | Contraseña | Rol |
|---|---|---|
| marco | marco123 | administrador |
| anthony | anthony123 | administrador |
| dependiente | dep123 | dependiente |

## Qué está conectado

- **Login real**: `js/auth.js` → `POST /api/auth/login`. El servidor devuelve usuario, rol y token CSRF y guarda una cookie firmada.
- **Guard de sesión en todas las páginas**: `js/layout.js` → `GET /api/auth/me`. Si no hay sesión, redirige al login.
- **Logout real**: `POST /api/auth/logout` + limpieza de `localStorage`.
- **CRUD de clientes**: `js/clientes.js` con `fetch` para listar, crear, editar y borrar. Validación en cliente **y** en servidor.
- **CRUD de los 7 catálogos**: áreas, categorías, distritos, materiales, personal, tratamientos y paquetes, vía `routes/catalogos_admin.py`. Solo el administrador escribe; cualquier usuario autenticado lee.
- **Citas**: se crean solo individuales; las de paquete nacen al vender un paquete. Desde Citas se gestionan los estados de todas.
- **Ventas de paquete**: la venta descuenta el stock una sola vez y genera N citas planificadas (una por tratamiento), todo en una transacción.
- **Reportes desde la BD**: 7 reportes que cruzan varias tablas, con **exportación PDF** y **envío por correo con el PDF adjunto**.
- **Administración de cuentas**: página `pages/usuarios.html`, solo para administradores.
- **Errores 404/403**: JSON en `/api/...`, páginas HTML en el resto.
- **Seguridad**: contraseñas hasheadas, SQL parametrizado, HTML escapado, cookie de sesión, token CSRF en cada escritura, cabeceras `CSP`/`nosniff`/`X-Frame-Options` y límite de intentos de login.
- **Internacionalización ES/EN**: botón en el sidebar; cubre menú, dashboard, clientes, citas, ventas, reportes, usuarios y 404/403. Los catálogos siguen en español (pendiente menor).
- **Responsive**: media queries para sidebar, tablas y tarjeta de login.

No hay datos mock: `js/data.js` se eliminó.

## Reglas de negocio importantes

- **Precio de un tratamiento** = costo de sus materiales. Los triggers de SQLite lo recalculan; no existe tarifa de personal (`personal` no tiene `tarifaHora`).
- **Precio de un paquete** = suma de los precios de sus tratamientos. Se calcula al crear/editar el paquete.
- **Precio de una cita de paquete** = precio del tratamiento dentro del paquete (no el precio total del paquete).
- **Stock**: se descuenta al vender el paquete y al marcar realizada una cita individual; al revertir el estado se devuelve.
- **Borrados con dependencias** devuelven `409` (tratamiento en paquete/cita, área/categoría/distrito/material/personal con dependencias).

## Probar la API con ThunderClient

Ver [`backend/README_API.md`](backend/README_API.md). Secuencia rápida:

1. `POST /api/auth/login` con `{"username":"marco","password":"marco123"}` → `200` + `csrf_token`.
2. `GET /api/clientes` → lista real desde `SPA.db`.
3. `POST /api/clientes` con `dni: "123"` → `400`.
4. `GET /api/reportes/top/pdf` → archivo PDF.
5. Login con `dependiente` y `DELETE /api/clientes/1` → `403`.

## Cumplimiento de los requisitos del profe

| Requisito | Estado | Comentario |
|---|---|---|
| CRUD simple y complejo (m:n) | ✅ | Clientes + los 7 catálogos; venta de paquete (m:n) con stock y citas. |
| Reporte con ≥2 tablas | ✅ | 7 reportes en `modelos/reportes.py`, expuestos en `/api/reportes`. |
| Salida PDF | ✅ | `/api/reportes/<clave>/pdf`, generado sin librerías extra. |
| Correo | ✅ | `/api/notificaciones/correo` adjunta el PDF del reporte; usa SMTP si hay variables de entorno, si no simula. |
| Responsive | ✅ | Bootstrap + `@media` en `styles.css`. |
| Colores/tipografía/componentes homogéneos | ✅ | `styles.css` + Bootstrap. |
| Comunicación asíncrona (AJAX) | ✅ | `fetch` en login, clientes, catálogos, citas, ventas, reportes y usuarios. |
| Componentes visuales ricos | ✅ | `datalist` con autocompletado, `date`/`time`, modales y `textarea` para observaciones. |
| Internacionalización | 🟡 | ES/EN parcial; falta completar los catálogos. |
| Validación cliente y servidor | ✅ | Clientes, usuarios, citas, ventas y catálogos. |
| Mensajes 404 / violación de acceso | ✅ | JSON en API + páginas `404.html` y `403.html`. |
| Al menos 2 roles | ✅ | `administrador` y `dependiente`. |
| Seguridad | ✅ | Hash, SQL parametrizado, CSRF, cabeceras, rate limit de login. |
| Auth y control de acceso en todos los módulos | ✅ | `requiere_rol()` en todos los blueprints. |
| Rol admin que gestione cuentas | ✅ | CRUD en `/api/usuarios`. |
| Informe técnico | ✅ | [`INFORME_TECNICO.md`](INFORME_TECNICO.md). |

## Pendientes menores

1. Terminar i18n ES/EN en los 7 catálogos (hoy en español).
2. Si se quiere mano de obra en el precio de un tratamiento, añadir la columna y su trigger.

## ⚠️ Cuidado con estos scripts

- `backend/prueba_datos.py` **borra `SPA.db`** y la regenera. No ejecutarlo sin avisar.
- `backend/test_trigger.py` modifica la BD (inserta y hace commit). No es solo lectura.

## Git

Rama de trabajo `frontend-anthony`; pull request a `main` de `OcramF16/Proyecto-Spa-Web`. Los `.rar`/`.zip` están prohibidos por `.gitignore`: versionar siempre archivos sueltos.
