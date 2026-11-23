
// VERIFICAR SESIÓN
const usuario = localStorage.getItem('usuario');
const rol = localStorage.getItem('rol');

if(!usuario || !rol){
    window.location.href = '../index.html';
}

// MOSTRAR USUARIO (solo si el elemento existe)
const bienvenida = document.getElementById('bienvenida');
if (bienvenida) {
    bienvenida.textContent = `Bienvenido, ${usuario}`;
}

const usuarioActual = document.getElementById('usuario-actual');
if (usuarioActual) {
    usuarioActual.textContent = `${usuario} (${rol})`;
}


// MENÚS POR ROL
const menus = {
    administrador: [
        {nombre: 'Clientes',      href: 'clientes.html'},
        {nombre: 'Áreas',         href: 'areas.html'},
        {nombre: 'Categorías',    href: 'categorias.html'},
        {nombre: 'Distritos',     href: 'distritos.html'},
        {nombre: 'Materiales',    href: 'materiales.html'},
        {nombre: 'Tratamientos',  href: 'tratamientos.html'},
        {nombre: 'Paquetes',      href: 'paquetes.html'},
        {nombre: 'Personal',      href: 'personal.html'},
        {nombre: 'Citas',         href: 'citas.html'},
        {nombre: 'Reportes',      href: 'reportes.html'}
    ],
    dependiente: [
        {nombre: 'Clientes',      href: 'clientes.html'},
        {nombre: 'Citas',         href: 'citas.html'},
        {nombre: 'Ventas',        href: 'ventas.html'}
    ]
};

// GENERAR SIDEBAR (solo si el <ul> existe)

const nav = document.getElementById('sidebar-nav');
if (nav) {
    const opciones = menus[rol] || [];
    opciones.forEach(function(opcion){
        const li = document.createElement('li');
        li.className = 'nav-item';

        const a = document.createElement('a');
        a.className = 'nav-link';
        a.href = opcion.href;
        a.textContent = opcion.nombre;

        li.appendChild(a);
        nav.appendChild(li);
    });
}

// LOGOUT (solo si el botón existe)
const btnLogout = document.getElementById('btn-logout');
if (btnLogout) {
    btnLogout.addEventListener('click', function(){
        localStorage.removeItem('usuario');
        localStorage.removeItem('rol');
        window.location.href = '../index.html';
    });
}