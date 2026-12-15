// CRUD de clientes conectado a la API (comunicación asíncrona / AJAX).
const tablaClientes = document.getElementById('tabla-clientes');
const btnNuevo = document.getElementById('btn-nuevo-cliente');
const modalElemento = document.getElementById('modal-cliente');
const modalTitulo = document.getElementById('modal-titulo');
const formCliente = document.getElementById('form-cliente');
const inputId = document.getElementById('cliente-id');
const inputNombre = document.getElementById('cliente-nombre');
const inputDni = document.getElementById('cliente-dni');
const inputTelefono = document.getElementById('cliente-telefono');
const inputEmail = document.getElementById('cliente-email');
const btnGuardar = document.getElementById('btn-guardar-cliente');
const formError = document.getElementById('form-error');
const divMensaje = document.getElementById('mensaje');

const modal = new bootstrap.Modal(modalElemento);

async function cargarClientes() {
    try {
        const clientes = await window.api('/api/clientes');
        tablaClientes.innerHTML = '';

        if (clientes.length === 0) {
            tablaClientes.innerHTML = `<tr><td colspan="5" class="text-center text-muted">${t('sinDatos')}</td></tr>`;
            return;
        }

        clientes.forEach(function (cliente) {
            const fila = document.createElement('tr');
            fila.innerHTML = `
                <td>${window.esc(cliente.nombreCliente)}</td>
                <td>${window.esc(cliente.dni)}</td>
                <td>${window.esc(cliente.telefono || '-')}</td>
                <td>${window.esc(cliente.email)}</td>
                <td class="text-end">
                    <button class="btn btn-sm btn-outline-primary" data-editar="${cliente.idcliente}">${t('editar')}</button>
                    <button class="btn btn-sm btn-outline-danger btn-eliminar" data-eliminar="${cliente.idcliente}">${t('eliminar')}</button>
                </td>`;
            tablaClientes.appendChild(fila);
        });

        // Sin onclick inline: el CSP del backend bloquea los manejadores inline.
        document.querySelectorAll('[data-editar]').forEach(function (boton) {
            boton.addEventListener('click', function () {
                abrirEditar(Number(boton.dataset.editar));
            });
        });
        document.querySelectorAll('[data-eliminar]').forEach(function (boton) {
            boton.addEventListener('click', function () {
                eliminarCliente(Number(boton.dataset.eliminar));
            });
        });

        const rol = window.rolActual || localStorage.getItem('rol');
        if (rol !== 'administrador') {
            document.querySelectorAll('.btn-eliminar').forEach(function (boton) {
                boton.disabled = true;
                boton.title = 'Solo administradores pueden eliminar';
            });
        }
    } catch (error) {
        mostrarMensaje(error.message, 'danger');
    }
}

btnNuevo.addEventListener('click', function () {
    modalTitulo.textContent = t('nuevoCliente');
    formCliente.reset();
    inputId.value = '';
    formError.classList.add('d-none');
    btnGuardar.disabled = true;
    limpiarValidaciones();
    modal.show();
});

window.abrirEditar = async function (id) {
    try {
        const cliente = await window.api(`/api/clientes/${id}`);
        modalTitulo.textContent = `${t('editar')} ${t('clientes')}`;
        inputId.value = cliente.idcliente;
        inputNombre.value = cliente.nombreCliente;
        inputDni.value = cliente.dni;
        inputTelefono.value = cliente.telefono || '';
        inputEmail.value = cliente.email;
        formError.classList.add('d-none');
        btnGuardar.disabled = false;
        limpiarValidaciones();
        modal.show();
    } catch (error) {
        mostrarMensaje(error.message, 'danger');
    }
};

inputNombre.addEventListener('input', validarFormulario);
inputDni.addEventListener('input', validarFormulario);
inputTelefono.addEventListener('input', validarFormulario);
inputEmail.addEventListener('input', validarFormulario);

function validarFormulario() {
    let valido = true;
    const nombre = inputNombre.value.trim();
    const nombreOk = nombre.length >= 2 && nombre.length <= 80
        && /^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s]+$/.test(nombre);
    inputNombre.classList.toggle('is-invalid', !nombreOk && nombre.length > 0);
    if (!nombreOk) valido = false;

    const dni = inputDni.value.trim();
    const dniOk = /^\d{11}$/.test(dni);
    inputDni.classList.toggle('is-invalid', !dniOk && dni.length > 0);
    if (!dniOk) valido = false;

    const tel = inputTelefono.value.trim();
    const telOk = tel === '' || (/^\d{7,15}$/.test(tel) && tel[0] !== '0');
    inputTelefono.classList.toggle('is-invalid', !telOk && tel.length > 0);
    if (!telOk) valido = false;

    const email = inputEmail.value.trim();
    const emailOk = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
    inputEmail.classList.toggle('is-invalid', !emailOk && email.length > 0);
    if (!emailOk) valido = false;

    btnGuardar.disabled = !valido;
    return valido;
}

function limpiarValidaciones() {
    [inputNombre, inputDni, inputTelefono, inputEmail].forEach(function (input) {
        input.classList.remove('is-invalid');
    });
}

btnGuardar.addEventListener('click', async function (evento) {
    evento.preventDefault();
    if (!validarFormulario()) return;

    const id = inputId.value;
    const datos = {
        nombreCliente: inputNombre.value.trim(),
        dni: inputDni.value.trim(),
        telefono: inputTelefono.value.trim() || null,
        email: inputEmail.value.trim()
    };

    btnGuardar.disabled = true;
    try {
        if (id === '') {
            await window.api('/api/clientes', { method: 'POST', body: JSON.stringify(datos) });
            mostrarMensaje('Cliente creado correctamente.', 'success');
        } else {
            await window.api(`/api/clientes/${id}`, { method: 'PUT', body: JSON.stringify(datos) });
            mostrarMensaje('Cliente actualizado correctamente.', 'success');
        }
        modal.hide();
        cargarClientes();
    } catch (error) {
        const detalle = error.campos ? Object.values(error.campos)[0] : error.message;
        formError.textContent = detalle;
        formError.classList.remove('d-none');
    } finally {
        btnGuardar.disabled = false;
    }
});

window.eliminarCliente = async function (id) {
    if (!confirm('¿Eliminar este cliente?')) return;
    try {
        const datos = await window.api(`/api/clientes/${id}`, { method: 'DELETE' });
        mostrarMensaje(datos.mensaje, 'success');
        cargarClientes();
    } catch (error) {
        mostrarMensaje(error.message, 'danger');
    }
};

function mostrarMensaje(texto, tipo) {
    divMensaje.textContent = texto;
    divMensaje.className = 'alert alert-' + tipo;
    divMensaje.classList.remove('d-none');
    setTimeout(function () { divMensaje.classList.add('d-none'); }, 4000);
}

cargarClientes();