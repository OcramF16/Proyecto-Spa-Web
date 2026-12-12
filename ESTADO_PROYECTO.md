README de estado — Bloques A y B
Guárdalo como ESTADO_PROYECTO.md en la raíz del repo. Está pensado para que Anthony (o cualquier compañero) entienda qué se hizo, por qué, qué falta y cómo probar.

markdown
# Estado del proyecto — Bloques A y B

> Documento para el equipo. Explica qué se corrigió en el Bloque A (seguridad y transacciones),
> qué se añadió en el Bloque B (Citas, Ventas y Catálogos conectados a SQLite),
> las decisiones de diseño tomadas y lo que queda pendiente para la defensa del martes.

## 1. Contexto

- **Proyecto:** Clínica SPA — frontend estático + API Flask + SQLite.
- **Rama de trabajo:** `bloque-a-seguridad` (parte de `main`).
- **Usuarios de prueba:** `marco/marco123` (admin), `anthony/anthony123` (admin), `dependiente/dep123` (dependiente).
- **Arranque local:**
  ```bash
  cd backend
  rm -f SPA.db                 # opcional, para empezar limpio
  python3 migrate.py
  python3 seed_usuarios.py
  python3 seed_datos.py        # 3 clientes, 2 tratamientos, 1 paquete, materiales, personal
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

Estado: decisión tomada, implementación pendiente. Ver P1.

4.2 Inconsistencia conocida de precios
BD: precio del tratamiento = solo materiales (126).

Mock data.js (página Tratamientos, aún no conectada): materiales + mano de obra (140).

Pendiente en P1: unificar. Opción (a) añadir mano de obra al trigger de BD, o (b) quitar mano de obra del mock.

5. Estado por requisito del profe
Requisito	Estado	Comentario
CRUD simple	✅	Clientes, con validación cliente + servidor
CRUD complejo (m:n)	✅	Venta de paquete: descuenta stock + crea N citas, atómico
Reporte ≥2 tablas	✅	7 reportes reales
Salida PDF	✅	/api/reportes/<clave>/pdf
Correo	🟡	Funciona; simula si no hay SMTP; falta adjuntar PDF
Responsive	✅	Bootstrap + media queries
Colores/tipografía homogéneos	✅	styles.css
AJAX	✅	login, clientes, citas, ventas, reportes, usuarios
Componentes ricos	🟡	<datalist>, date/time pickers, <textarea>; falta textarea resize:none y mejora del datalist
i18n	🟡	Parcial; falta en páginas con mocks (áreas, categorías, etc.)
Validación cliente+servidor	✅	Clientes, citas, ventas, usuarios
404 / acceso denegado	✅	JSON en /api/*, HTML en páginas
2 roles	✅	admin / dependiente
Seguridad	✅	CSRF, cookies seguras, headers, hash, SQL parametrizado
Auth en todos los módulos	✅	Backend protege todas las rutas existentes
Admin gestiona cuentas	✅	CRUD usuarios
Informe técnico	❌	Pendiente de redactar
6. Pendiente — P1 (para la defensa)
Ordenado por impacto en nota:

6.1 Implementar Opción A (Citas sin "tipo=paquete")
frontend/pages/citas.html: quitar <option value="paquete">.

frontend/js/citas.js: eliminar lógica de inputVenta, divVenta, ventaData. Solo individuales.

6.2 Conectar los 8 módulos que aún usan data.js
Áreas, categorías, distritos, materiales, tratamientos, paquetes, personal, útiles.

Ruta rápida: routes/crud_generico.py con whitelist de tablas/columnas + frontend/js/crud.js genérico.

Decisión pendiente: ¿CRUD genérico o específico por módulo? (recomendado: genérico, para cubrir todo el martes).

Bloqueante para la defensa: si el profe abre Materiales o Tratamientos y ve datos falsos, contradice el requisito general.

6.3 Unificar precio del tratamiento (126 vs 140)
Añadir mano de obra al trigger o quitarla del mock. Afecta a Paquetes, Citas y Ventas.

6.4 Pulir el datalist de cliente
Mostrar solo nombre en la sugerencia; buscar por nombre o DNI por separado.

6.5 resize: none en el textarea de observaciones
css
#c-obs { resize: none; }
6.6 PDF adjunto en correo
/api/notificaciones/correo acepta adjuntos=[(nombre, contenido, mime)]. Ya soportado en utils/correo.py; falta pasarle el PDF desde reportes.js.

6.7 i18n en las páginas conectadas
Añadir data-i18n a los literales de citas y ventas; completar diccionario ES/EN.

6.8 Informe técnico
Estructura: portada, resumen ES/EN, introducción, desarrollo (descripción, requisitos, reglas de negocio, modelo lógico, cumplimiento de objetivos), conclusiones, referencias.

7. Problemas conocidos / notas para Anthony
No borres SPA.db delante del profe. seed_datos.py no siembra si ya hay clientes (guarda idempotente).

cookies.txt en backend/ es local; no está en .gitignore pero no debe commitearse. Añadirlo.

pruebas_bloqueA.py es de pruebas; excluir del commit.

Caducidad de token CSRF: si reinicias el servidor o cambias de terminal, $TOKEN y cookies.txt dejan de ser válidos. Refresca con:

bash
LOGIN=$(curl -s -c cookies.txt -X POST http://127.0.0.1:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"marco","password":"marco123"}')
TOKEN=$(echo "$LOGIN" | python3 -c "import sys,json;print(json.load(sys.stdin)['csrf_token'])")
Rama de trabajo: bloque-a-seguridad. PR a main pendiente de revisión.

El catch-all /api/* acepta GET/POST/PUT/DELETE/PATCH → las rutas inexistentes devuelven JSON 404 correctamente.

8. Git y flujo de trabajo
Rama actual: bloque-a-seguridad (desde main).

Commit del Bloque A ya subido. Bloque B pendiente de commit.

Anthony: probar en local con git fetch origin && git checkout bloque-a-seguridad && git pull, ejecutar los pasos de arranque y seguir el checklist de la sección 2.2 y 3.3.

No commitear: SPA.db, cookies.txt, pruebas_bloqueA.py, __pycache__/, .env.

9. Qué probar antes de la defensa (checklist rápido)
□ Login admin y dependiente.
□ Clientes: crear, editar, borrar (admin), validación DNI inválido → 400.
□ Ventas: crear venta, ver 2 citas generadas, ver stock descontado una vez.
□ Citas: marcar realizada → stock baja; revertir → stock sube; material_cita se vacía.
□ Reportes: ejecutar los 7, descargar PDF de uno.
□ Correo: enviar notificación (simula si no hay SMTP).
□ Usuarios: admin crea/edita/borra; dependiente no ve la página.
□ 404 en /api/no-existe → JSON; /pages/no-existe.html → HTML.
□ Headers de seguridad con curl -I /.
Última actualización: 2026-12-12. Documento mantenido por el equipo.