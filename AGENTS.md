# AGENTS.md — Proyecto-Spa-Web

Web de Clínica SPA: frontend estático + API Flask sobre SQLite. Sin build, sin npm, sin tests automatizados. Visión general y cumplimiento de requisitos: `README.md`; referencia de endpoints: `backend/README_API.md`.

## Git / colaboración

- Rama de trabajo: `frontend-anthony`; PR a `main` de `OcramF16/Proyecto-Spa-Web` (`origin`, SSH).
- Nunca versionar `.rar`/`.zip`: están en `.gitignore`. Si Marco envía un comprimido, extraer y commitear archivos sueltos.

## Arrancar y verificar

```bash
cd backend
python3 -m pip install -r requirements.txt   # Flask==3.1.3
python3 seed_usuarios.py                      # crea tabla usuario + hashes; llama a migrate.py
python3 seed_datos.py                         # catálogos y clientes demo (solo si la BD está vacía)
python3 seed_demo.py                          # venta + citas demo para que los reportes tengan datos
python3 app.py                                # http://127.0.0.1:5000
```

- Ejecutar desde `backend/`: `prueba_datos.py` y `test_trigger.py` usan `SPA.db` relativo; los módulos importan `config`, `db`, `routes`, `GestionBD` como absolutos.
- Verificación rápida sin servidor: `cd backend && python3 -c "from app import app; print(app.url_map)"`.
- La API se prueba a mano con ThunderClient (no hay pytest). Requests y bodies: `backend/README_API.md`.

## Arquitectura no obvia

- `backend/app.py` → `create_app()`: registra blueprints **y sirve `../frontend`** en `/` (mismo origen, no hace falta CORS).
- `backend/routes/auth.py` → sesión Flask en cookie + `requiere_rol()`: 401 sin sesión, 403 si el rol no sirve. Todos los blueprints lo importan.
- Blueprints registrados en `app.py`: `clientes`, `catalogos` (selects), `catalogos_admin` (CRUD), `citas`, `venta_paquete`, `reportes` (con `pdf.py`), `usuarios` (admin), `notificaciones` (SMTP o simulado).
- `routes/reportes.py` reutiliza `modelos/reportes.py` con un adaptador sobre `db.py`: no duplicar el SQL de Marco.
- `backend/db.py` → una conexión por petición en `flask.g`, `sqlite3.Row`, `PRAGMA foreign_keys = ON`.
- `backend/config.py` exporta `DB_PATH` tanto a nivel módulo como en `Config` (los scripts lo importan directo).
- `frontend/` es estático con Bootstrap/JS vendorizados. `js/api.js` centraliza `fetch`; todas las vistas (`auth`, `layout`, `clientes`, `reportes`, `usuarios`, `citas`, `ventas` y los catálogos) usan la API. `js/data.js` ya no existe: no hay datos mock.
- `js/i18n.js` ES/EN parcial; el botón de idioma lo inyecta `layout.js`. `styles.css` tiene los `@media` de responsive y las páginas `404.html`/`403.html`.
- `routes/catalogos_admin.py` expone el CRUD de áreas, categorías, distritos, materiales, personal, tratamientos y paquetes (`/api/areas`, `/api/categorias`, ...). Solo el administrador escribe; cualquier usuario autenticado lee.
- El código Tkinter original de Marco (`GestionBD/`, `modelos/`, `contratos/`, `mocks/`, `interfaces/`, `main.py`) **no es la API Flask**; no añadir rutas ahí.

## Peligros

- `backend/prueba_datos.py` borra `SPA.db` con `os.remove` y la regenera. Nunca ejecutarlo sin avisar.
- `backend/test_trigger.py` inserta en `material_tratamiento` y hace commit: cambia la BD, no es solo lectura.
- `migrate.py`/`seed_usuarios.py`/`seed_datos.py`/`seed_demo.py` escriben en `SPA.db`, que está en `.gitignore` (no se versiona). Tras un clon hay que ejecutar los seeds para tener datos.
- Roles: `administrador` / `dependiente`; solo admin puede `DELETE /api/clientes/<id>` y usar `/api/usuarios`.
- Validación duplicada: `frontend/js/clientes.js` ↔ `backend/routes/clientes.py` (DNI 11 dígitos, teléfono ≥7 sin empezar por 0, email) y `frontend/js/usuarios.js` ↔ `backend/routes/usuarios.py`. Cambiar ambas capas. Los catálogos validan en `frontend/js/<modulo>.js` y `backend/routes/catalogos_admin.py`.
- `personal` no tiene columna `tarifaHora`: el costo de un tratamiento es solo el de sus materiales (`precio` lo recalculan los triggers de SQLite). Si se quiere mano de obra, hay que añadir la columna y su trigger.
- Sin SMTP configurado, `/api/notificaciones/correo` solo simula el envío; no es un fallo.
- Usuarios web: `marco/marco123`, `anthony/anthony123` (admin) y `dependiente/dep123`. Los de `interfaces/login_ui.py` (`kendry`, `angel`) son del escritorio, no de la web.
