// Guard de sesión real: se valida contra /api/auth/me en cada página.
const usuarioCache = localStorage.getItem('usuario');
const rolCache = localStorage.getItem('rol');

if (!usuarioCache || !rolCache) {
    window.location.href = '../index.html';
}

const menus = {
    administrador: [
        { nombre: 'clientes', href: 'clientes.html' },
        { nombre: 'areas', href: 'areas.html' },
        { nombre: 'categorias', href: 'categorias.html' },
        { nombre: 'distritos', href: 'distritos.html' },
        { nombre: 'materiales', href: 'materiales.html' },
        { nombre: 'tratamientos', href: 'tratamientos.html' },
        { nombre: 'paquetes', href: 'paquetes.html' },
        { nombre: 'personal', href: 'personal.html' },
        { nombre: 'citas', href: 'citas.html' },
        { nombre: 'reportes', href: 'reportes.html' },
        { nombre: 'usuarios', href: 'usuarios.html' }
    ],
    dependiente: [
        { nombre: 'clientes', href: 'clientes.html' },
        { nombre: 'citas', href: 'citas.html' },
        { nombre: 'reportes', href: 'reportes.html' },
        { nombre: 'ventas', href: 'ventas.html' }
    ]
};

function pintarInterfaz(usuario, rol) {
    window.usuarioActual = usuario;
    window.rolActual = rol;

    const bienvenida = document.getElementById('bienvenida');
    if (bienvenida) bienvenida.textContent = `${t('bienvenido')}, ${usuario}`;

    const actual = document.getElementById('usuario-actual');
    if (actual) actual.textContent = `${usuario} (${rol})`;

    const nav = document.getElementById('sidebar-nav');
    if (nav) {
        nav.innerHTML = '';
        (menus[rol] || []).forEach(function (opcion) {
            const li = document.createElement('li');
            li.className = 'nav-item';
            const a = document.createElement('a');
            a.className = 'nav-link';
            if (window.location.pathname.endsWith('/' + opcion.href)) a.classList.add('active');
            a.href = opcion.href;
            a.textContent = t(opcion.nombre);
            li.appendChild(a);
            nav.appendChild(li);
        });
    }

    const btnLogout = document.getElementById('btn-logout');
    if (btnLogout) {
        btnLogout.textContent = t('logout');
        btnLogout.addEventListener('click', async function () {
            try { await window.api('/api/auth/logout', { method: 'POST' }); } catch (error) { /* igual cerramos */ }
            localStorage.removeItem('usuario');
            localStorage.removeItem('rol');
            sessionStorage.removeItem('csrf_token');
            window.location.href = '../index.html';
        });
    }

    const sidebar = document.querySelector('.sidebar');
    if (sidebar && typeof window.cambiarIdioma === 'function') {
        const btnIdioma = document.createElement('button');
        btnIdioma.type = 'button';
        btnIdioma.className = 'btn btn-sm btn-outline-light w-100 mt-2';
        btnIdioma.textContent = t('idioma');
        btnIdioma.addEventListener('click', window.cambiarIdioma);
        sidebar.appendChild(btnIdioma);
    }

    if (typeof window.aplicarI18n === 'function') window.aplicarI18n();
}

async function verificarSesion() {
    try {
        const datos = await window.api('/api/auth/me');
        localStorage.setItem('usuario', datos.usuario);
        localStorage.setItem('rol', datos.rol);
        // /me devuelve un token CSRF: guardarlo permite escribir también
        // si la página se abre en otra pestaña (sessionStorage es por pestaña).
        if (datos.csrf_token) sessionStorage.setItem('csrf_token', datos.csrf_token);
        pintarInterfaz(datos.usuario, datos.rol);
    } catch (error) {
        localStorage.removeItem('usuario');
        localStorage.removeItem('rol');
        window.location.href = '../index.html';
    }
}

verificarSesion();
