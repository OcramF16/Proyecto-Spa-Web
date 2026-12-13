// Helper único para hablar con la API. Todas las vistas usan esta función.
window.api = async function (url, opciones = {}) {
    const metodo = (opciones.method || 'GET').toUpperCase();
    const headers = { 'Content-Type': 'application/json', ...(opciones.headers || {}) };

    if (metodo !== 'GET' && metodo !== 'HEAD') {
        const token = sessionStorage.getItem('csrf_token') || '';
        if (token) headers['X-CSRF-Token'] = token;
    }

    const respuesta = await fetch(url, {
        credentials: 'same-origin',
        ...opciones,
        headers
    });

    if (respuesta.status === 401 && !url.includes('/api/auth/login')) {
        sessionStorage.removeItem('csrf_token');
        localStorage.removeItem('usuario');
        localStorage.removeItem('rol');
        window.location.href = '/index.html';
    }

    let datos = {};
    try {
        datos = await respuesta.json();
    } catch (error) {
        datos = {};
    }

    if (!respuesta.ok) {
        const fallo = new Error(datos.error || `Error ${respuesta.status}`);
        fallo.campos = datos.campos;
        fallo.estado = respuesta.status;
        throw fallo;
    }
    return datos;
};

// Convierte un error de la API en un texto legible (incluye errores por campo).
window.textoError = function (error) {
    if (error && error.campos) {
        const mensajes = Object.values(error.campos);
        if (mensajes.length) return mensajes.join(' ');
    }
    return (error && error.message) || 'Ocurrió un error inesperado.';
};

// Escapa HTML para evitar inyección al pintar datos del servidor en la tabla.
window.esc = function (texto) {
    return String(texto === null || texto === undefined ? '' : texto).replace(/[&<>"']/g, function (caracter) {
        return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[caracter];
    });
};