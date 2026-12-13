// Administración de cuentas (solo administradores; el backend vuelve a verificarlo).
const tablaUsuarios = document.getElementById('tabla-usuarios');
const btnNuevoUsuario = document.getElementById('btn-nuevo-usuario');
const modalUsuario = new bootstrap.Modal(document.getElementById('modal-usuario'));
const formUsuario = document.getElementById('form-usuario');
const idUsuario = document.getElementById('usuario-id');
const inputUsername = document.getElementById('usuario-username');
const inputPassword = document.getElementById('usuario-password');
const inputRol = document.getElementById('usuario-rol');
const mensajeUsuarios = document.getElementById('mensaje-usuarios');
const usuariosPorId = {};

async function cargar() {
    try {
        const usuarios = await window.api('/api/usuarios');
        tablaUsuarios.innerHTML = '';
        usuarios.forEach(function (usuario) {
            usuariosPorId[usuario.idusuario] = usuario;
            const fila = document.createElement('tr');
            fila.innerHTML = `
                <td>${window.esc(usuario.username)}</td>
                <td>${window.esc(usuario.rol)}</td>
                <td>${usuario.activo ? 'Sí' : 'No'}</td>
                <td class="text-end">
                    <button class="btn btn-sm btn-outline-primary" data-editar="${usuario.idusuario}">${t('editar')}</button>
                    <button class="btn btn-sm btn-outline-danger" data-eliminar="${usuario.idusuario}">${t('eliminar')}</button>
                </td>`;
            tablaUsuarios.appendChild(fila);
        });

        // Sin onclick inline: el CSP del backend bloquea los manejadores inline.
        document.querySelectorAll('[data-editar]').forEach(function (boton) {
            boton.addEventListener('click', function () {
                const usuario = usuariosPorId[Number(boton.dataset.editar)];
                if (usuario) editarUsuario(usuario.idusuario, usuario.username, usuario.rol);
            });
        });
        document.querySelectorAll('[data-eliminar]').forEach(function (boton) {
            boton.addEventListener('click', function () {
                borrarUsuario(Number(boton.dataset.eliminar));
            });
        });
    } catch (error) {
        aviso(error.message, 'danger');
    }
}

btnNuevoUsuario.addEventListener('click', function () {
    formUsuario.reset();
    idUsuario.value = '';
    inputPassword.required = true;
    modalUsuario.show();
});

window.editarUsuario = function (id, username, rol) {
    idUsuario.value = id;
    inputUsername.value = username;
    inputRol.value = rol;
    inputPassword.value = '';
    inputPassword.required = false;
    modalUsuario.show();
};

formUsuario.addEventListener('submit', async function (evento) {
    evento.preventDefault();
    const datos = { username: inputUsername.value.trim(), rol: inputRol.value };
    if (inputPassword.value) datos.password = inputPassword.value;

    try {
        if (idUsuario.value) {
            await window.api(`/api/usuarios/${idUsuario.value}`, { method: 'PUT', body: JSON.stringify(datos) });
            aviso('Usuario actualizado.', 'success');
        } else {
            datos.password = inputPassword.value;
            await window.api('/api/usuarios', { method: 'POST', body: JSON.stringify(datos) });
            aviso('Usuario creado.', 'success');
        }
        modalUsuario.hide();
        cargar();
    } catch (error) {
        aviso(error.message, 'danger');
    }
});

window.borrarUsuario = async function (id) {
    if (!confirm('¿Eliminar este usuario?')) return;
    try {
        const datos = await window.api(`/api/usuarios/${id}`, { method: 'DELETE' });
        aviso(datos.mensaje, 'success');
        cargar();
    } catch (error) {
        aviso(error.message, 'danger');
    }
};

function aviso(texto, tipo) {
    mensajeUsuarios.textContent = texto;
    mensajeUsuarios.className = 'alert alert-' + tipo;
    mensajeUsuarios.classList.remove('d-none');
    setTimeout(function () { mensajeUsuarios.classList.add('d-none'); }, 4000);
}

cargar();
