// Login contra la API: el servidor decide el usuario y el rol.
const formLogin = document.getElementById('form-login');
const inputUsername = document.getElementById('username');
const inputPassword = document.getElementById('password');
const btnLogin = document.getElementById('btn-login');
const divError = document.getElementById('login-error');

formLogin.addEventListener('submit', async function (evento) {
    evento.preventDefault();
    divError.classList.add('d-none');

    const username = inputUsername.value.trim();
    const password = inputPassword.value;

    if (!username || !password) {
        mostrarError('Ingrese usuario y contraseña.');
        return;
    }

    btnLogin.disabled = true;
    btnLogin.textContent = 'Ingresando...';

    try {
        const datos = await window.api('/api/auth/login', {
            method: 'POST',
            body: JSON.stringify({ username: username, password: password })
        });

        localStorage.setItem('usuario', datos.usuario);
        localStorage.setItem('rol', datos.rol);
        sessionStorage.setItem('csrf_token', datos.csrf_token);
        window.location.href = 'pages/dashboard.html';
    } catch (error) {
        mostrarError(error.message || 'No se pudo iniciar sesión.');
    } finally {
        btnLogin.disabled = false;
        btnLogin.textContent = 'Ingresar';
    }
});

function mostrarError(mensaje) {
    divError.textContent = mensaje;
    divError.classList.remove('d-none');
}