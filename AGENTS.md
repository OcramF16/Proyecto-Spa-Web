# AGENTS.md — Proyecto-Spa-Web

Web de Clínica SPA: frontend estático + API Flask sobre SQLite. Sin build, sin npm, sin tests automatizados.

## Git / colaboración

- Rama de trabajo: `frontend-anthony`; PR a `main` de `OcramF16/Proyecto-Spa-Web` (`origin`, SSH).
- Nunca versionar `.rar`/`.zip`: están en `.gitignore`. Si Marco envía un comprimido, extraer y commitear archivos sueltos.

## Arrancar y verificar

```bash
cd backend
python3 -m pip install -r requirements.txt   # Flask==3.1.3
python3 seed_usuarios.py                      # crea tabla usuario + hashes; llama a migrate.py
python3 app.py                                # http://127.0.0.1:5000
```

- Ejecutar desde `backend/`: `prueba_datos.py` y `test_trigger.py` usan `SPA.db` relativo; los módulos importan `config`, `db`, `routes`, `GestionBD` como absolutos.
- Verificación rápida sin servidor: `cd backend && python3 -c "from app import app; print(app.url_map)"`.
- La API se prueba a mano con ThunderClient (no hay pytest). Requests y bodies: `backend/README_API.md`.

## Arquitectura no obvia

- `backend/app.py` → `create_app()`: registra blueprints **y sirve `../frontend`** en `/` (mismo origen, no hace falta CORS).
- `backend/routes/auth.py` → sesión Flask en cookie + `requiere_rol()`: 401 sin sesión, 403 si el rol no sirve. `clientes.py` lo importa.
- `backend/db.py` → una conexión por petición en `flask.g`, `sqlite3.Row`, `PRAGMA foreign_keys = ON`.
- `backend/config.py` exporta `DB_PATH` tanto a nivel módulo como en `Config` (los scripts lo importan directo).
- `frontend/` es estático con Bootstrap/JS vendorizados; `js/data.js` sigue siendo mock y `js/auth.js` aún usa localStorage (pendiente conectar a `/api/auth/login`).
- El código Tkinter original de Marco (`GestionBD/`, `modelos/`, `contratos/`, `mocks/`, `interfaces/`, `main.py`) **no es la API Flask**; no añadir rutas ahí.

## Peligros

- `backend/prueba_datos.py` borra `SPA.db` con `os.remove` y la regenera. Nunca ejecutarlo sin avisar.
- `backend/test_trigger.py` inserta en `material_tratamiento` y hace commit: cambia la BD, no es solo lectura.
- `migrate.py`/`seed_usuarios.py` escriben en el `SPA.db` versionado: esperar diff binario y commitearlo.
- Roles: `administrador` / `dependiente`; solo admin puede `DELETE /api/clientes/<id>`.
- Validación de clientes duplicada en `frontend/js/clientes.js` y `backend/routes/clientes.py` (DNI 11 dígitos, teléfono ≥7 sin empezar por 0, email). Cambiar ambas.
- Usuarios web: `marco/marco123`, `anthony/anthony123` (admin) y `dependiente/dep123`. Los de `interfaces/login_ui.py` (`kendry`, `angel`) son del escritorio, no de la web.
