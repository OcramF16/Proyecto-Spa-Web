# Clínica SPA — Proyecto de Programación Web

Sistema web para la gestión de una clínica SPA: **frontend estático + API Flask + SQLite**.

## Estructura

```
frontend/   HTML, CSS y JS (Bootstrap local, sin bundler)
backend/    API Flask, scripts de BD y documentación de endpoints
  app.py              entrada de la app; también sirve el frontend
  config.py           clave secreta y ruta de SPA.db
  db.py               conexión SQLite por petición (flask.g)
  migrate.py          crea/actualiza tablas y triggers
  seed_usuarios.py    carga usuarios con contraseñas hasheadas
  pdf.py              generador PDF sin dependencias externas
  routes/             auth, clientes, reportes, usuarios, notificaciones
  utils/correo.py     envío SMTP (o simulación en desarrollo)
  README_API.md       referencia de endpoints y pruebas en ThunderClient
AGENTS.md   memoria para sesiones de OpenCode en este repo
```

## Arrancar

```bash
cd backend
python3 -m pip install -r requirements.txt
python3 seed_usuarios.py       # idempotente:tabla usuario + 3 cuentas
python3 app.py                 # http://127.0.0.1:5000
```

Abre **http://127.0.0.1:5000/**. No hace falta abrir los HTML directamente: Flask los sirve y así el `fetch` funciona con la misma sesión (sin CORS).

### Usuarios de prueba

| Usuario | Contraseña | Rol |
|---|---|---|
| marco | marco123 | administrador |
| anthony | anthony123 | administrador |
| dependiente | dep123 | dependiente |

## Qué ya está conectado

- **Login real**: `js/auth.js` → `POST /api/auth/login`. El servidor devuelve usuario y rol y guarda una cookie firmada.
- **Guard de sesión en todas las páginas**: `js/layout.js` → `GET /api/auth/me`. Si no hay sesión, redirige al login.
- **Logout real**: `POST /api/auth/logout` + limpieza de `localStorage`.
- **CRUD de clientes con AJAX**: `js/clientes.js` usa `fetch` para listar, crear, editar y borrar. La validación está en cliente **y** en servidor.
- **Reportes desde la BD**: 7 reportes que cruzan varias tablas, con **exportación PDF** y botón de **notificación por correo**.
- **Administración de cuentas**: página `pages/usuarios.html`, solo para administradores.
- **Errores 404/403**: JSON en `/api/...`, páginas HTML en el resto.
- **Internacionalización ES/EN**: botón en el sidebar; cubre menú, dashboard, clientes, reportes y usuarios.
- **Responsive**: media queries para sidebar, tablas y tarjeta de login.

El resto de módulos (áreas, categorías, citas, paquetes, etc.) siguen mostrando datos de ejemplo de `js/data.js` mientras se montan sus endpoints.

## Probar la API con ThunderClient

Ver [`backend/README_API.md`](backend/README_API.md). Secuencia rápida:

1. `POST /api/auth/login` con `{"username":"marco","password":"marco123"}` → `200`.
2. `GET /api/clientes` → lista real desde `SPA.db`.
3. `POST /api/clientes` con `dni: "123"` → `400`.
4. `GET /api/reportes/top/pdf` → archivo PDF.
5. Login con `dependiente` y `DELETE /api/clientes/1` → `403`.

## Cumplimiento de los requisitos del profe

| Requisito | Estado | Comentario |
|---|---|---|
| CRUD simple y complejo (m:n) | 🟡 | API completa para clientes; BD y modelos ya tienen el resto, faltan endpoints. |
| Reporte con ≥2 tablas | ✅ | 7 reportes en `modelos/reportes.py`, expuestos en `/api/reportes`. |
| Salida PDF | ✅ | `/api/reportes/<clave>/pdf`, generado sin librerías extra. |
| Correo | 🟡 | `/api/notificaciones/correo`; usa SMTP si hay variables de entorno, si no simula. |
| Responsive | ✅ | Bootstrap + `@media` en `styles.css`. |
| Colores/tipografía/componentes homogéneos | ✅ | `styles.css` + Bootstrap. |
| Comunicación asíncrona (AJAX) | ✅ | `fetch` en login, clientes, reportes y usuarios. |
| Componentes visuales ricos | 🟡 | `date`/`time`, selectores y modales; faltan autocompletado y editor memo. |
| Internacionalización | 🟡 | ES/EN parcial (páginas conectadas). |
| Validación cliente y servidor | ✅ | Clientes y usuarios; se replica la misma regla en ambos lados. |
| Mensajes 404 / violación de acceso | ✅ | JSON en API + páginas `404.html` y `403.html`. |
| Al menos 2 roles | ✅ | `administrador` y `dependiente`. |
| Seguridad | 🟡 | Contraseñas hasheadas, SQL parametrizado, HTML escapado, sesión firmada. Falta CSRF. |
| Auth y control de acceso en todos los módulos | 🟡 | Guard global en el frontend; el backend protege los endpoints existentes. |
| Rol admin que gestione cuentas | ✅ | CRUD en `/api/usuarios`. |
| Informe técnico | ❌ | Pendiente de entrega. |

## Pendientes priorizados

1. Endpoints de citas, paquetes y ventas (modelos complejos y relaciones m:n) y conectar sus páginas.
2. Autocompletado de cliente/tratamiento y editor memo para observaciones.
3. Enviar el PDF **adjunto** por correo (hoy se envía una notificación).
4. Extender i18n a las páginas que aún usan mocks.
5. Redactar el informe técnico.

## ⚠️ Cuidado con estos scripts

- `backend/prueba_datos.py` **borra `SPA.db`** y la regenera. No ejecutarlo sin avisar.
- `backend/test_trigger.py` modifica la BD (inserta y hace commit). No es solo lectura.

## Git

Rama de trabajo `frontend-anthony`; pull request a `main` de `OcramF16/Proyecto-Spa-Web`. Los `.rar`/`.zip` están prohibidos por `.gitignore`:Versionar siempre archivos sueltos.
