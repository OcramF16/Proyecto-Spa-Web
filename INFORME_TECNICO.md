# Informe Técnico — Clínica SPA

**Proyecto:** Sistema web de gestión para una clínica SPA
**Curso:** Programación Web
**Integrantes:** Anthony · Marco
**Repositorio:** `OcramF16/Proyecto-Spa-Web`
**Rama de entrega:** `frontend-anthony`
**Fecha:** 13 de diciembre de 2026

---

## Resumen

El presente informe describe el desarrollo de una aplicación web para la gestión de una clínica SPA. El sistema combina un frontend estático (HTML, CSS y JavaScript con Bootstrap) con una API REST construida en Flask sobre una base de datos SQLite. La aplicación cubre la autenticación con dos roles, el CRUD de clientes y de siete catálogos, la gestión de citas, la venta de paquetes con descuento de stock y generación automática de citas, siete reportes que cruzan varias tablas, exportación a PDF y envío de esos reportes por correo electrónico con el PDF adjunto. Se implementaron medidas de seguridad como el hash de contraseñas, el uso de consultas parametrizadas, la protección CSRF, cabeceras de seguridad y un límite de intentos de inicio de sesión. El resultado es un sistema funcional, verificable y reproducible mediante scripts de siembra de datos.

**Palabras clave:** Flask, SQLite, API REST, Bootstrap, seguridad web, reportes, PDF.

## Abstract

This report describes the development of a web application for managing a SPA clinic. The system combines a static frontend (HTML, CSS and JavaScript with Bootstrap) and a REST API built with Flask on top of a SQLite database. It provides authentication with two roles, CRUD for clients and seven catalogs, appointment management, package sales that deduct stock and automatically generate appointments, seven multi-table reports, PDF export, and email delivery of those reports with the PDF attached. Security measures include password hashing, parameterized queries, CSRF protection, security headers and login rate limiting. The result is a functional, verifiable and reproducible system backed by data-seeding scripts.

**Keywords:** Flask, SQLite, REST API, Bootstrap, web security, reports, PDF.

---

## 1. Introducción

### 1.1 Contexto

Una clínica SPA necesita administrar clientes, personal, tratamientos, paquetes, materiales, citas y ventas. El proyecto parte del modelo de datos y la lógica de negocio de una aplicación de escritorio existente (Tkinter con SQLite) y los expone a través de una aplicación web accesible desde el navegador.

### 1.2 Objetivos

- Construir una aplicación web completa con frontend y backend propios.
- Reutilizar el modelo de datos y la lógica de negocio existentes, sin duplicar el SQL.
- Cumplir los requisitos académicos: CRUD simple y complejo, reportes multi-tabla, PDF, correo, AJAX, responsive, internacionalización, validación en cliente y servidor, roles y seguridad.
- Entregar un sistema reproducible: cualquiera puede clonar el repositorio, ejecutar los scripts y probar la aplicación.

### 1.3 Alcance

La aplicación permite iniciar sesión, administrar clientes y catálogos, registrar citas individuales, vender paquetes (que generan citas), consultar reportes, exportarlos a PDF y enviarlos por correo. La administración de cuentas está reservada al rol de administrador.

---

## 2. Desarrollo

### 2.1 Arquitectura

El sistema sigue una arquitectura cliente-servidor en un **mismo origen**:

```
Navegador (frontend estático)
        │  fetch (JSON, cookie de sesión, X-CSRF-Token)
        ▼
Flask (API REST) ─── Blueprints por dominio
        │
        ▼
SQLite (SPA.db) + triggers de precio
```

- El **frontend** se sirve desde Flask (`send_from_directory`), por lo que no hay CORS ni configuración de servidor adicional.
- El **backend** expone una API REST JSON organizada en *blueprints*: `auth`, `clientes`, `catalogos`, `catalogos_admin`, `citas`, `venta_paquete`, `reportes`, `usuarios` y `notificaciones`.
- La **base de datos** es un único archivo SQLite (`SPA.db`) no versionado; se crea con `migrate.py` y se rellena con scripts de siembra.

### 2.2 Tecnologías

| Capa | Tecnología |
|---|---|
| Frontend | HTML5, CSS3, JavaScript (ES6, `fetch`), Bootstrap local |
| Backend | Python 3, Flask 3.1 |
| Base de datos | SQLite (con `PRAGMA foreign_keys = ON`) |
| Generación de PDF | Módulo propio sin dependencias externas (`pdf.py`) |
| Correo | `smtplib` (SMTP real o simulación en desarrollo) |
| Control de versiones | Git / GitHub |

### 2.3 Estructura del repositorio

```
frontend/    Vistas HTML, estilos y JavaScript
  js/api.js          fetch centralizado (sesión + CSRF)
  js/layout.js       menú, guard de sesión, idioma
  js/i18n.js         diccionario ES/EN
  js/<modulo>.js     lógica de cada vista
backend/
  app.py             create_app(): registra blueprints y sirve el frontend
  config.py          SECRET_KEY, rutas, cookies
  db.py              conexión por petición (flask.g)
  migrate.py         tablas y triggers
  seed_usuarios.py   usuarios con hash
  seed_datos.py      catálogos y clientes de ejemplo
  seed_demo.py       venta + citas para los reportes
  pdf.py             generador de PDF
  routes/            blueprints de la API
  utils/correo.py    envío SMTP o simulado
  README_API.md      referencia de endpoints
```

### 2.4 Frontend

- **`js/api.js`** centraliza las peticiones `fetch`: añade la cookie de sesión y la cabecera `X-CSRF-Token` en las escrituras, interpreta errores y expone utilidades comunes.
- **`js/layout.js`** construye el menú lateral, protege las páginas (redirige al login si no hay sesión) e inyecta el botón de idioma.
- **`js/i18n.js`** implementa la internacionalización ES/EN con preferencia guardada en `localStorage`. Cubre menú, dashboard, clientes, citas, ventas, reportes, usuarios y las páginas 404/403; los catálogos permanecen en español (pendiente menor).
- **Autocompletado** con `<datalist>` para clientes y tratamientos; **modales** para alta y edición; `date`/`time` para fechas y horas; `textarea` para observaciones.
- **Responsive** con Bootstrap y `@media` en `styles.css` para sidebar, tablas y login.

### 2.5 Backend y API

Cada módulo tiene su *blueprint* en `backend/routes/`. La autenticación se resuelve con una cookie de sesión firmada y los decoradores `requiere_rol()` (401 sin sesión, 403 sin permiso) y `requiere_csrf` (403 sin token en escrituras). Las respuestas de error son consistentes: `400` con `campos`, `404`, `409` por conflicto y `429` por exceso de intentos de login.

La documentación detallada de endpoints, cuerpos JSON y ejemplos está en [`backend/README_API.md`](backend/README_API.md).

### 2.6 Flujo de negocio principal

1. El **dependiente** o **administrador** registra un cliente.
2. Se crea una **venta de paquete**: en una sola transacción se valida el stock, se descuenta una vez, se registra la venta y se generan N citas planificadas (una por tratamiento del paquete, en fechas consecutivas).
3. En **Citas** se gestiona el ciclo de vida: `planificada → realizada → cancelada / no_asistio`.
4. Al marcar **realizada** una cita individual se descuenta stock y se registra el material usado; al revertir el estado se devuelve el stock.
5. En **Reportes** se consultan siete informes, se descargan en PDF o se envían por correo con el PDF adjunto.

**Decisión de diseño (Opción A):** la venta es el único punto de creación de citas de paquete. La página Citas solo crea citas individuales y gestiona los estados de todas; para una cita de paquete, conserva su venta y tratamiento y permite editar agenda y estado. Esto evita duplicar citas sobre una misma venta y datos inconsistentes.

---

## 3. Modelo lógico de datos

La base de datos consta de las siguientes tablas y relaciones principales:

| Tabla | Propósito | Claves / relaciones |
|---|---|---|
| `cliente` | Clientes de la clínica | PK `idcliente`; `dni` único |
| `area` | Áreas de trabajo | PK `idarea`; `cantPersonalFijo` |
| `categoria` | Categorías de tratamiento | PK `codCategoria` |
| `distrito` | Distritos | PK `codDistrito` |
| `material` | Materiales con stock y precio | PK `idmaterial` |
| `personal` | Empleados | PK `idEmpleado`; FK `area_idarea`, `distrito_codDistrito` |
| `tratamiento` | Servicios | PK `idtratamiento`; FK `categoria_codCategoria` |
| `tratamiento_personal` | m:n tratamiento–personal | PK compuesta; FKs a `tratamiento` y `personal` |
| `material_tratamiento` | m:n tratamiento–material (cantidad) | PK compuesta; FKs a `tratamiento` y `material` |
| `paquete` | Paquetes de tratamientos | PK `idpaquete` |
| `detalle_paquete` | m:n paquete–tratamiento | PK compuesta; FKs a `paquete` y `tratamiento` |
| `venta_paquete` | Ventas de paquetes | PK `idventa_paquete`; FK `cliente_idcliente`, `paquete_idpaquete` |
| `cita` | Citas (individuales o de paquete) | PK `idSolicitud`; FK tratamiento, cliente y `idventa_paquete` (nullable) |
| `asignacion_cita_personal` | m:n cita–personal | PK compuesta; FKs a `cita` y `personal` |
| `material_cita` | Material usado por cita | PK compuesta; FKs a `cita` y `material` |
| `usuario` | Cuentas web | PK `idusuario`; `username` único, `password_hash`, `rol`, `activo` |

### 3.1 Relaciones m:n

El modelo incluye cuatro relaciones muchos-a-muchos: `tratamiento_personal`, `material_tratamiento`, `detalle_paquete`, `asignacion_cita_personal` y `material_cita`. La venta de paquete es la operación compleja que combina varias de ellas.

### 3.2 Triggers de precio

Los precios se mantienen coherentes mediante triggers de SQLite:

- El **precio de un tratamiento** se recalcula como la suma de `cantidadNecesaria × precioUnidad` de sus materiales, al insertar, actualizar o borrar en `material_tratamiento` y al cambiar el precio de un material.
- El **precio de un paquete** se recalcula como la suma de los precios de sus tratamientos, al insertar, actualizar o borrar en `detalle_paquete`.

Por ello, el precio de un tratamiento representa únicamente el **costo de materiales**; no incluye mano de obra (la tabla `personal` no tiene tarifa por hora). Si se quisiera incluir, habría que añadir la columna y su trigger.

---

## 4. Reglas de negocio

- **Precio de tratamiento** = costo de materiales (calculado por triggers).
- **Precio de paquete** = suma de los precios de sus tratamientos (calculado al crear/editar).
- **Precio de cita de paquete** = precio del tratamiento dentro del paquete, no el total del paquete.
- **Stock**: se descuenta al vender el paquete y al marcar realizada una cita individual; se devuelve al revertir.
- **Citas de paquete**: solo se crean desde Ventas; desde Citas no se pueden crear ni desvincular.
- **Personal fijo**: no se puede superar el cupo `cantPersonalFijo` del área; a un tratamiento solo se le asigna personal fijo.
- **Borrados con dependencias**: devuelven `409` (tratamiento en paquete o cita; área, categoría, distrito, material o personal con dependencias).
- **Nombres y DNI únicos**: los duplicados devuelven `409`.

---

## 5. Seguridad

| Medida | Implementación |
|---|---|
| Contraseñas | `werkzeug.security.generate_password_hash` / `check_password_hash` |
| Inyección SQL | Consultas parametrizadas (`?`) en toda la API |
| XSS | Escape de HTML en el renderizado (`window.esc`) y cabecera CSP |
| CSRF | Token en sesión, validado con `secrets.compare_digest`; cabecera `X-CSRF-Token` |
| Sesión | Cookie firmada con `SECRET_KEY`; `HttpOnly` y `SameSite=Lax` |
| Autorización | `requiere_rol()` en todos los endpoints; escritura de catálogos solo admin |
| Fuerza bruta | Máximo 5 intentos de login por minuto e IP (`429`) |
| Cabeceras | `Content-Security-Policy`, `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy` |
| Errores | JSON en `/api/*`, páginas HTML 404/403 en el resto |

---

## 6. Cumplimiento de requisitos

| Requisito | Estado | Evidencia |
|---|---|---|
| CRUD simple | ✅ | Clientes y catálogos con validación en cliente y servidor |
| CRUD complejo (m:n) | ✅ | Venta de paquete atómica con stock y citas |
| Reporte con ≥2 tablas | ✅ | 7 reportes en `modelos/reportes.py` |
| Salida PDF | ✅ | `/api/reportes/<clave>/pdf` |
| Correo | ✅ | `/api/notificaciones/correo` con PDF adjunto |
| Responsive | ✅ | Bootstrap + `@media` |
| Colores/tipografía homogéneos | ✅ | `styles.css` |
| Comunicación asíncrona (AJAX) | ✅ | `fetch` en todos los módulos |
| Componentes visuales ricos | ✅ | `datalist`, `date`/`time`, modales, `textarea` |
| Internacionalización | 🟡 | ES/EN parcial (catálogos en español) |
| Validación cliente y servidor | ✅ | Reglas replicadas en ambos lados |
| Mensajes 404 / acceso denegado | ✅ | JSON + páginas `404.html` / `403.html` |
| Al menos 2 roles | ✅ | `administrador` y `dependiente` |
| Seguridad | ✅ | Hash, CSRF, cabeceras, rate limit, SQL parametrizado |
| Auth en todos los módulos | ✅ | `requiere_rol()` global |
| Admin gestiona cuentas | ✅ | CRUD `/api/usuarios` |
| Informe técnico | ✅ | Este documento |

---

## 7. Pruebas realizadas

Las pruebas se ejecutaron con el cliente de pruebas de Flask sobre **copias** de la base de datos (para no ensuciar los datos reales), además de verificación manual en el navegador:

- **Autenticación**: login correcto/incorrecto, logout, `GET /api/auth/me`, límite de intentos.
- **Clientes**: alta, edición, borrado, validaciones (DNI de 11 dígitos, teléfono, email) y `403` para dependiente al borrar.
- **Catálogos**: CRUD de los siete catálogos, duplicados (`409`), cupo de personal fijo y borrados con dependencias (`409`).
- **Citas**: creación solo individual, rechazo de citas de paquete (`400`), conservación de venta/tratamiento al editar, descuento y devolución de stock.
- **Ventas**: creación atómica, generación de citas y descuento de stock una sola vez.
- **Reportes**: los siete con datos de `seed_demo.py`; PDF válido (`%PDF`); correo simulado con y sin adjunto; reporte inválido (`400`).
- **Permisos y CSRF**: escritura sin token (`403`), rol insuficiente (`403`), sin sesión (`401`).
- **Errores**: API inexistente (`404` JSON) y página inexistente (`404` HTML).

Se verificó la sintaxis de todos los JavaScript con `node --check` y de los módulos Python con `py_compile`.

---

## 8. Conclusiones

El sistema cumple los requisitos planteados: ofrece CRUD simple y complejo, reportes multi-tabla, PDF, correo con adjunto, AJAX, responsive, dos roles y un conjunto sólido de medidas de seguridad. La reutilización del modelo de datos original mediante adaptadores evitó duplicar la lógica SQL, y los scripts de siembra hacen que el proyecto sea reproducible.

### 8.1 Trabajo futuro

- Completar la internacionalización ES/EN en los siete catálogos.
- Incorporar mano de obra al precio de los tratamientos (columna y trigger nuevos), si el negocio lo requiere.
- Añadir pruebas automatizadas (pytest) para la API.

---

## 9. Referencias

- Flask Documentation. <https://flask.palletsprojects.com/>
- SQLite Documentation — Foreign Keys y Triggers. <https://www.sqlite.org/docs.html>
- Bootstrap 5 Documentation. <https://getbootstrap.com/docs/5.3/>
- MDN Web Docs — Fetch API. <https://developer.mozilla.org/es/docs/Web/API/Fetch_API>
- OWASP — Cross-Site Request Forgery Prevention Cheat Sheet. <https://cheatsheetseries.owasp.org/>
- Documentación interna: [`README.md`](README.md), [`backend/README_API.md`](backend/README_API.md) y [`ESTADO_PROYECTO.md`](ESTADO_PROYECTO.md).
