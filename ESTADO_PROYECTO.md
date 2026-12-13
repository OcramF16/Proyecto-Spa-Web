README de estado — Bloques A y B
Guárdalo como ESTADO_PROYECTO.md en la raíz del repo. Está pensado para que Anthony (o cualquier compañero) entienda qué se hizo, por qué, qué falta y cómo probar.

markdown
# Estado del proyecto — Bloques A y B

> Documento para el equipo. Explica qué se corrigió en el Bloque A (seguridad y transacciones),
> qué se añadió en el Bloque B (Citas, Ventas y Catálogos conectados a SQLite),
> las decisiones de diseño tomadas y lo que queda pendiente para la defensa del martes.

## 1. Contexto

- **Proyecto:** Clínica SPA — frontend estático + API Flask + SQLite.
- **Rama de trabajo:** `frontend-anthony` (incluye `main` y los bloques A y B).
- **Usuarios de prueba:** `marco/marco123` (admin), `anthony/anthony123` (admin), `dependiente/dep123` (dependiente).
- **Arranque local:**
  ```bash
  cd backend
  rm -f SPA.db                 # opcional, para empezar limpio
  python3 migrate.py
  python3 seed_usuarios.py
  python3 seed_datos.py        # 3 clientes, 2 tratamientos, 1 paquete, materiales, personal
  python3 seed_demo.py         # venta + citas demo para que los reportes tengan datos
  python3 app.py               # http://127.0.0.1:5000
2. Bloque A — Seguridad, roles y transacciones atómicas
2.1 Qué se corrigió
Archivo	Corrección
config.py	SECRET_KEY obligatoria en producción; cookies HttpOnly, SameSite=Lax, Secure en prod; DEBUG desde entorno
db.py	execute() con commit opcional + helpers commit() / rollback() para transacciones multi-paso
GestionBD/Database.py	execute_query(raise_on_error=True) para no tragarse errores dentro de transacciones
routes/auth.py	Token CSRF, decorador @requiere_csrf, rate limit login (5/min), /me devuelve csrf_token
routes/clientes.py	@requiere_rol() en GET/POST/PUT; @requiere_csrf en POST/PUT/DELETE
routes/usuarios.py	@requiere_csrf en POST/PUT/DELETE
routes/reportes.py	@requiere_rol() en todos los endpoints (antes eran públicos)
routes/notificaciones.py	@requiere_csrf en POST
app.py	Cabeceras de seguridad (CSP, X-Frame-Options, X-Content-Type-Options, Referrer-Policy); catch-all /api/*; debug desde config
utils/correo.py	try/except SMTP; soporte de adjuntos
migrate.py	PRAGMA foreign_keys = ON en la conexión de usuario
frontend/js/api.js	Bug de override de headers corregido; envía X-CSRF-Token en métodos no GET; limpia sessionStorage en 401
frontend/js/auth.js	Guarda csrf_token en sessionStorage tras login
modelos/cita.py	Precio desde paquete usaba precio total del paquete → ahora precio del tratamiento; doble descuento de stock → solo al marcar realizada y solo en citas individuales; devolución de stock al revertir; transacción única
modelos/venta_paquete.py	Commits individuales dentro del bucle rompían atomicidad → transacción única; cita inline para evitar transacción anidada; precio de cita con JOIN a tratamiento
2.2 Cómo se valida (resumen)
GET /api/clientes sin cookie → 401.

POST /api/clientes sin X-CSRF-Token → 403.

DELETE /api/clientes/1 con rol dependiente → 403.

Venta con stock insuficiente → 400, sin crear venta ni citas, stock intacto.

Cita individual planificada → no toca stock; realizada → descuenta una vez; revertir → devuelve.

curl -I / → cabeceras CSP, X-Frame-Options, X-Content-Type-Options, Referrer-Policy.

3. Bloque B — Citas, Ventas y Catálogos reales
3.1 Archivos nuevos
Archivo	Función
backend/utils/adaptadores.py	AdaptadorFlask: expone la interfaz de GestionBD.Database sobre la conexión de Flask (db.py). Permite reutilizar Cita y VentaPaquete sin transacciones anidadas
backend/routes/catalogos.py	GET /api/catalogos/{clientes,tratamientos,paquetes,ventas,materiales,categorias,areas,distritos,personal,detalle_paquete/<id>} para poblar selects y autocompletado
backend/routes/citas.py	CRUD HTTP de citas; delega en modelos/cita.py
backend/routes/venta_paquete.py	CRUD HTTP de ventas; delega en modelos/venta_paquete.py (transacción atómica: descuenta stock, crea N citas planificada)
backend/seed_datos.py	Datos demo idempotentes (solo siembra si cliente está vacío)
3.2 Archivos modificados
Archivo	Cambio
backend/app.py	Registra catalogos, citas, venta_paquete; catch-all /api/* acepta todos los métodos
frontend/pages/citas.html	Elimina data.js; autocompletado (<datalist>) para cliente y tratamiento; <textarea> para observaciones; precio solo informativo
frontend/js/citas.js	Conectado a /api/citas y /api/catalogos; precio lo calcula el servidor (precioRegistrado: 0)
frontend/pages/ventas.html	Elimina data.js; autocompletado cliente; paquete en <select>
frontend/js/ventas.js	Conectado a /api/venta_paquete y /api/catalogos
frontend/js/i18n.js	Nuevas claves nuevaCita, nuevaVenta (ES/EN)
3.3 Flujo actual de negocio
Dependiente → Ventas → Nueva Venta: crea la venta, descuenta stock del paquete una sola vez y genera N citas en estado planificada (una por tratamiento, fechas consecutivas desde fechaInicio).

Citas: gestiona el ciclo de vida (planificada → realizada → cancelada / no_asistio). Cita individual realizada descuenta stock; revertir lo devuelve.

Precio de cada cita: viene del tratamiento, no del paquete completo. El paquete "Spa Relax" cuesta 162, pero sus citas valen 126 (Masaje) y 36 (Facial).

4. Decisiones de diseño tomadas
4.1 Opción A — "Ventas crea, Citas gestiona"
Se acordó que la venta es el único punto de creación de citas de paquete. En Citas se eliminará la opción "tipo=paquete". Citas solo crea individuales y gestiona estados de las existentes.

Motivo: hoy hay duplicación. Desde Citas se puede elegir "tipo=paquete", seleccionar una venta existente y crear otra cita sobre esa venta, dejando datos inconsistentes.

Estado: **implementado**. Citas solo crea individuales; el backend rechaza crear citas de paquete. Las citas de paquete se siguen editando (fecha, hora, estado, observaciones), pero conservan su venta y tratamiento.

4.2 Inconsistencia de precios (resuelta)
El precio del tratamiento es solo el costo de materiales (el trigger de SQLite lo recalcula). El mock `data.js` se eliminó y la página Tratamientos ya no muestra mano de obra. `personal` no tiene `tarifaHora`; si se quisiera mano de obra habría que añadir la columna y su trigger.

5. Estado por requisito del profe
Requisito	Estado	Comentario
CRUD simple	✅	Clientes y los 7 catálogos (áreas, categorías, distritos, materiales, personal, tratamientos, paquetes), con validación cliente + servidor
CRUD complejo (m:n)	✅	Venta de paquete: descuenta stock + crea N citas, atómico
Reporte ≥2 tablas	✅	7 reportes reales
Salida PDF	✅	/api/reportes/<clave>/pdf
Correo	✅	Adjunta el PDF del reporte; simula si no hay SMTP
Responsive	✅	Bootstrap + media queries
Colores/tipografía homogéneos	✅	styles.css
AJAX	✅	login, clientes, catálogos, citas, ventas, reportes, usuarios
Componentes ricos	✅	<datalist> con autocompletado, date/time pickers, modales y <textarea> (sin resize)
i18n	🟡	Parcial; falta completar ES/EN en las páginas conectadas
Validación cliente+servidor	✅	Clientes, citas, ventas, usuarios y catálogos
404 / acceso denegado	✅	JSON en /api/*, HTML en páginas
2 roles	✅	admin / dependiente
Seguridad	✅	CSRF, cookies seguras, headers, hash, SQL parametrizado
Auth en todos los módulos	✅	Backend protege todas las rutas existentes
Admin gestiona cuentas	✅	CRUD usuarios
Informe técnico	✅	INFORME_TECNICO.md en la raíz del repo
6. Pendiente — P1 (para la defensa)
Ordenado por impacto en nota:

6.1 Opción A — Citas sin "tipo=paquete" (✅ hecho)
`frontend/pages/citas.html`: se quitó la opción "Paquete" y el select de venta.

`frontend/js/citas.js`: se eliminó la lógica de `inputVenta`, `divVenta` y `ventaData`; solo crea individuales.

`backend/routes/citas.py`: `POST /api/citas` rechaza `idventa_paquete`; al editar una cita de paquete conserva su venta y tratamiento.

6.2 Conectar los módulos que usaban data.js (✅ hecho)
Áreas, categorías, distritos, materiales, tratamientos, paquetes y personal ya usan la API (`routes/catalogos_admin.py`). `js/data.js` se eliminó. No existe módulo "útiles" en el repositorio.

6.3 Precio del tratamiento (✅ resuelto)
El precio es solo el costo de materiales, tal como lo calcula el trigger de SQLite. La UI ya no muestra mano de obra ni tarifa por hora.

6.4 Pulir el datalist de cliente
Mostrar solo nombre en la sugerencia; buscar por nombre o DNI por separado.

6.5 resize: none en el textarea de observaciones (✅ hecho)
Añadido `#c-obs { resize: none; }` en `frontend/css/styles.css`.

6.6 PDF adjunto en correo (✅ hecho)
`/api/notificaciones/correo` acepta `reporte` y `parametros`: el backend genera el PDF con `generar_pdf_reporte()` y lo adjunta. `reportes.js` envía la clave del reporte y sus filtros.

6.7 i18n en las páginas conectadas (🟡 pendiente menor)
Citas y ventas ya tienen data-i18n; falta completar ES/EN en los 7 catálogos.

6.8 Informe técnico (✅ hecho)
`INFORME_TECNICO.md`: portada, resumen ES/EN, introducción, desarrollo, modelo lógico, reglas de negocio, seguridad, cumplimiento, pruebas, conclusiones y referencias.

7. Problemas conocidos / notas para Anthony
No borres SPA.db delante del profe. seed_datos.py no siembra si ya hay clientes (guarda idempotente).

cookies.txt y SPA.db ya están en `.gitignore`; no se versionan.

pruebas_bloqueA.py y los artefactos de prueba se eliminaron del repo.

Caducidad de token CSRF: si reinicias el servidor o cambias de terminal, $TOKEN y cookies.txt dejan de ser válidos. Refresca con:

bash
LOGIN=$(curl -s -c cookies.txt -X POST http://127.0.0.1:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"marco","password":"marco123"}')
TOKEN=$(echo "$LOGIN" | python3 -c "import sys,json;print(json.load(sys.stdin)['csrf_token'])")
Rama de trabajo: frontend-anthony. PR a main pendiente de revisión.

El catch-all /api/* acepta GET/POST/PUT/DELETE/PATCH → las rutas inexistentes devuelven JSON 404 correctamente.

8. Git y flujo de trabajo
Rama actual: frontend-anthony (incluye main + bloques A y B).

Bloques A y B, conexión de catálogos y seed_demo: subidos a origin/frontend-anthony. PR a main pendiente de revisión.

Anthony: probar en local con git fetch origin && git checkout frontend-anthony && git pull, ejecutar los pasos de arranque y seguir los checklists de las secciones 2.2, 3.3 y 9.

No commitear: SPA.db, cookies.txt, __pycache__/, .env (ya cubiertos por .gitignore).

9. Qué probar antes de la defensa (checklist rápido)
□ Login admin y dependiente.
□ Clientes: crear, editar, borrar (admin), validación DNI inválido → 400.
□ Ventas: crear venta, ver 2 citas generadas, ver stock descontado una vez.
□ Catálogos: crear/editar/borrar en áreas, categorías, distritos, materiales, personal, tratamientos y paquetes.
□ Citas: solo permite crear individuales; una cita de paquete conserva su venta y tratamiento al editar.
□ Citas: marcar realizada → stock baja; revertir → stock sube; material_cita se vacía.
□ Reportes: ejecutar los 7 con datos de `seed_demo.py`, descargar PDF de uno.
□ Correo: enviar el reporte con PDF adjunto (simula si no hay SMTP).
□ Usuarios: admin crea/edita/borra; dependiente no ve la página.
□ 404 en /api/no-existe → JSON; /pages/no-existe.html → HTML.
□ Headers de seguridad con curl -I /.
Última actualización: 2026-12-13. Documento mantenido por el equipo.