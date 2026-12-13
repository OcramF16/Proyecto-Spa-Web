// Internacionalización mínima: ES/EN con preferencia guardada en localStorage.
const DICCIONARIO = {
    es: {
        clientes: 'Clientes', areas: 'Áreas', categorias: 'Categorías',
        distritos: 'Distritos', materiales: 'Materiales', tratamientos: 'Tratamientos',
        paquetes: 'Paquetes', personal: 'Personal', citas: 'Citas',
        reportes: 'Reportes', ventas: 'Ventas', usuarios: 'Usuarios',
        logout: 'Cerrar Sesión', idioma: 'ES / EN',
        bienvenido: 'Bienvenido', seleccione: 'Seleccione una opción del menú lateral para comenzar.',
        nuevoCliente: '+ Nuevo Cliente', nombre: 'Nombre', dni: 'DNI',
        telefono: 'Teléfono', email: 'Email', acciones: 'Acciones',
        guardar: 'Guardar', cancelar: 'Cancelar', editar: 'Editar', eliminar: 'Eliminar',
        sinDatos: 'Sin datos', ejecutar: 'Ejecutar', descargarPdf: 'Descargar PDF',
        notificar: 'Notificar por correo', filtros: 'Filtros del reporte',
        nombreCompleto: 'Nombre completo', mensaje: 'Mensaje', asunto: 'Asunto',
        destinatario: 'Destinatario', contrasena: 'Contraseña', rol: 'Rol',
        volver: 'Volver al inicio', paginaNo: 'Página no encontrada',
        accesoDenegado: 'Acceso denegado',
        nuevaCita: '+ Nueva Cita', nuevaVenta: '+ Nueva Venta',
    },
    en: {
        clientes: 'Clients', areas: 'Areas', categorias: 'Categories',
        distritos: 'Districts', materiales: 'Materials', tratamientos: 'Treatments',
        paquetes: 'Packages', personal: 'Staff', citas: 'Appointments',
        reportes: 'Reports', ventas: 'Sales', usuarios: 'Users',
        logout: 'Log out', idioma: 'ES / EN',
        bienvenido: 'Welcome', seleccione: 'Choose an option from the side menu to start.',
        nuevoCliente: '+ New Client', nombre: 'Name', dni: 'ID',
        telefono: 'Phone', email: 'Email', acciones: 'Actions',
        guardar: 'Save', cancelar: 'Cancel', editar: 'Edit', eliminar: 'Delete',
        sinDatos: 'No data', ejecutar: 'Run', descargarPdf: 'Download PDF',
        notificar: 'Notify by email', filtros: 'Report filters',
        nombreCompleto: 'Full name', mensaje: 'Message', asunto: 'Subject',
        destinatario: 'Recipient', contrasena: 'Password', rol: 'Role',
        volver: 'Back to home', paginaNo: 'Page not found',
        accesoDenegado: 'Access denied',
        nuevaCita: '+ New Appointment', nuevaVenta: '+ New Sale',
    }
};

let idioma = localStorage.getItem('idioma') || 'es';

window.t = function (clave) {
    return (DICCIONARIO[idioma] || DICCIONARIO.es)[clave] || clave;
};

window.aplicarI18n = function () {
    document.querySelectorAll('[data-i18n]').forEach(function (elemento) {
        elemento.textContent = t(elemento.dataset.i18n);
    });
    document.documentElement.lang = idioma;
};

window.cambiarIdioma = function () {
    idioma = idioma === 'es' ? 'en' : 'es';
    localStorage.setItem('idioma', idioma);
    window.location.reload();
};

// Se aplica solo al cargar: así las páginas 404/403 no necesitan <script> inline,
// que el CSP del backend bloquea.
document.addEventListener('DOMContentLoaded', function () {
    window.aplicarI18n();
});
