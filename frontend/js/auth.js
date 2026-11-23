const usuarios = [
    { username: 'marco',        password: 'marco123',   rol: 'administrador'},
    { username: 'anthony',      password: 'anthony123', rol: 'administrador'},
    { username: 'dependiente',  password: 'dep123',     rol: 'dependiente'}
];


const formLogin = document.getElementById('form-login');
const inputUsername = document.getElementById('username');
const inputPassword = document.getElementById('password');
const btnLogin = document.getElementById('btn-login');
const divError = document.getElementById('login-error');

formLogin.addEventListener('submit', function (evento){
    evento.preventDefault();

    divError.classList.add('d-none');

    const username = inputUsername.value.trim();
    const password = inputPassword.value;

    if(!username || !password){
        mostrarError('Ingrese usuario y contraseña.');
        return;
    }

    const usuario = usuarios.find(u => u.username === username);

    if(!usuario || usuario.password !== password){
        mostrarError('Usuario o contraseña incorrectos.');
        return;
    }

    localStorage.setItem('usuario', usuario.username);
    localStorage.setItem('rol', usuario.rol);

    window.location.href = 'pages/dashboard.html';
});

    function mostrarError(mensaje){
        divError.textContent = mensaje;
        divError.classList.remove('d-none');
    }
