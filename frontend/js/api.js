// Helper único para hablar con la API. Todas las vistas usan esta función.
window.api = async function (url, opciones = {}) {
    const respuesta = await fetch(url, {
        credentials: 'same-origin',
        headers: { 'Content-Type': 'application/json', ...(opciones.headers || {}) },
        ...opciones
    });

    if (respuesta.status === 401 && !url.includes('/api/auth/login')) {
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

// Escapa HTML para evitar inyección al pintar datos del servidor en la tabla.
window.esc = function (texto) {
    return String(texto === null || texto === undefined ? '' : texto).replace(/[&<>"']/g, function (caracter) {
        return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[caracter];
    });
};
