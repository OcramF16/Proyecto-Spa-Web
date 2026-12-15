// Citas: aquí solo se crean individuales. Las de paquete nacen desde Ventas.
const tabla = document.getElementById('tabla');
const btnNuevo = document.getElementById('btn-nuevo');
const modalEl = document.getElementById('modal');
const modalTitulo = document.getElementById('modal-titulo');
const form = document.getElementById('form');
const inputId = document.getElementById('item-id');
const inputCliBusq = document.getElementById('c-cliente-busqueda');
const inputCli = document.getElementById('c-cliente');
const listaClientes = document.getElementById('dl-clientes');
const inputFecha = document.getElementById('c-fecha');
const inputHora = document.getElementById('c-hora');
const inputTratBusq = document.getElementById('c-tratamiento-busqueda');
const inputTrat = document.getElementById('c-tratamiento');
const listaTrat = document.getElementById('dl-tratamientos');
const inputEstado = document.getElementById('c-estado');
const inputPrecio = document.getElementById('c-precio');
const inputObs = document.getElementById('c-obs');
const notaPaquete = document.getElementById('nota-paquete');
const btnGuardar = document.getElementById('btn-guardar');
const divMensaje = document.getElementById('mensaje');
const cError = document.getElementById('c-error');
const modal = new bootstrap.Modal(modalEl);

let clientesMap = {};
let tratMap = {};
let tratPrecios = {};

function hoyISO() {
    return new Date().toISOString().split('T')[0];
}

async function cargarTodo() {
    const [clientes, tratamientos] = await Promise.all([
        window.api('/api/catalogos/clientes'),
        window.api('/api/catalogos/tratamientos'),
    ]);
    clientesMap = {}; listaClientes.innerHTML = '';
    clientes.forEach(c => {
        const key = `${c.texto} (${c.dni})`;
        clientesMap[key] = c.id;
        const op = document.createElement('option');
        op.value = key;
        listaClientes.appendChild(op);
    });
    tratMap = {}; tratPrecios = {}; listaTrat.innerHTML = '';
    tratamientos.forEach(t => {
        tratMap[t.texto] = { id: t.id, precio: Number(t.precio) };
        tratPrecios[t.id] = Number(t.precio);
        const op = document.createElement('option');
        op.value = t.texto;
        listaTrat.appendChild(op);
    });
}

async function cargar() {
    tabla.innerHTML = '';
    try {
        const items = await window.api('/api/citas');
        if (items.length === 0) {
            tabla.innerHTML = `<tr><td colspan="7" class="text-center text-muted py-3">No hay citas.</td></tr>`;
            return;
        }
        items.forEach(c => {
            const servicio = c.nombrePaquete
                ? `Paquete: ${window.esc(c.nombrePaquete)}`
                : window.esc(c.nombreTratamiento);
            const hora = (c.horaCita || '').length >= 16
                ? c.horaCita.substring(11, 16)
                : (c.horaCita || '');
            const fila = document.createElement('tr');
            fila.innerHTML = `
                <td>${window.esc(c.fecha)}</td>
                <td>${window.esc(hora)}</td>
                <td>${window.esc(c.nombreCliente)}</td>
                <td>${servicio}</td>
                <td>$${Number(c.precioRegistrado).toFixed(2)}</td>
                <td><span class="badge bg-info text-dark">${window.esc(c.estado)}</span></td>
                <td class="text-end">
                    <button class="btn btn-sm btn-outline-primary" data-editar="${c.idSolicitud}">${t('editar')}</button>
                    <button class="btn btn-sm btn-outline-danger" data-eliminar="${c.idSolicitud}">${t('eliminar')}</button>
                </td>`;
            tabla.appendChild(fila);
        });
        document.querySelectorAll('[data-editar]').forEach(b =>
            b.addEventListener('click', () => abrirEditar(Number(b.dataset.editar))));
        document.querySelectorAll('[data-eliminar]').forEach(b =>
            b.addEventListener('click', () => eliminar(Number(b.dataset.eliminar))));
    } catch (error) {
        aviso(window.textoError ? window.textoError(error) : error.message, 'danger');
    }
}

function actualizarPrecio() {
    const precio = inputTrat.value ? (tratPrecios[Number(inputTrat.value)] || 0) : 0;
    inputPrecio.value = precio.toFixed(2);
}

inputCliBusq.addEventListener('input', () => {
    inputCli.value = clientesMap[inputCliBusq.value] || '';
});

inputTratBusq.addEventListener('input', () => {
    const tt = tratMap[inputTratBusq.value];
    inputTrat.value = tt ? tt.id : '';
    actualizarPrecio();
});

function limpiarFormulario() {
    form.reset();
    inputId.value = '';
    inputCli.value = '';
    inputCliBusq.value = '';
    inputTrat.value = '';
    inputTratBusq.value = '';
    inputTratBusq.disabled = false;
    inputPrecio.value = '0.00';
    notaPaquete.classList.add('d-none');
    inputFecha.removeAttribute('min');
    inputFecha.removeAttribute('max');
    cError.classList.add('d-none');
}

btnNuevo.addEventListener('click', async () => {
    modalTitulo.textContent = 'Nueva Cita';
    limpiarFormulario();
    inputFecha.min = hoyISO();
    inputFecha.value = hoyISO();
    inputHora.value = '10:00';
    try { await cargarTodo(); } catch (e) { aviso(window.textoError ? window.textoError(e) : e.message, 'danger'); }
    modal.show();
});

async function abrirEditar(id) {
    try {
        await cargarTodo();
        const c = await window.api(`/api/citas/${id}`);
        modalTitulo.textContent = 'Editar Cita';
        limpiarFormulario();
        inputId.value = c.idSolicitud;
        const clienteKey = Object.keys(clientesMap).find(k => clientesMap[k] === c.cliente_idcliente);
        if (clienteKey) { inputCliBusq.value = clienteKey; inputCli.value = c.cliente_idcliente; }
        inputFecha.value = c.fecha;
        inputFecha.min = c.fecha;
        inputHora.value = (c.horaCita || '').length >= 16 ? c.horaCita.substring(11, 16) : (c.horaCita || '');
        inputEstado.value = c.estado;
        inputObs.value = c.observaciones || '';
        const tratKey = Object.keys(tratMap).find(k => tratMap[k].id === c.tratamiento_idtratamiento);
        if (tratKey) { inputTratBusq.value = tratKey; inputTrat.value = tratMap[tratKey].id; }
        if (c.idventa_paquete) {
            notaPaquete.classList.remove('d-none');
            inputTratBusq.disabled = true;
        }
        actualizarPrecio();
        modal.show();
    } catch (error) {
        aviso(window.textoError ? window.textoError(error) : error.message, 'danger');
    }
}

btnGuardar.addEventListener('click', async (e) => {
    e.preventDefault();
    if (!inputFecha.value || !inputHora.value) { avisoModal('Fecha y hora son obligatorias.'); return; }
    if (!inputCli.value) { avisoModal('Seleccione un cliente válido de la lista.'); return; }
    if (!inputTrat.value) { avisoModal('Seleccione un tratamiento válido.'); return; }

    if (inputEstado.value === 'realizada') {
        const ok = await window.confirmar(
            '¿Marcar esta cita como realizada? Una vez realizada NO se puede revertir y se descontará stock del material.',
            { titulo: 'Marcar como realizada', claseSi: 'btn-success', botonSi: 'Sí, realizada' }
        );
        if (!ok) return;
    }

    const datos = {
        cliente_idcliente: Number(inputCli.value),
        fecha: inputFecha.value,
        horaCita: `${inputFecha.value}T${inputHora.value}`,
        estado: inputEstado.value,
        precioRegistrado: 0,
        observaciones: inputObs.value.trim() || null,
        idventa_paquete: null,
        tratamiento_idtratamiento: Number(inputTrat.value),
    };

    try {
        if (inputId.value === '') {
            await window.api('/api/citas', { method: 'POST', body: JSON.stringify(datos) });
            aviso('Cita creada correctamente.', 'success');
        } else {
            await window.api(`/api/citas/${inputId.value}`, { method: 'PUT', body: JSON.stringify(datos) });
            aviso('Cita actualizada correctamente.', 'success');
        }
        modal.hide();
        await cargar();
    } catch (error) {
        avisoModal(window.textoError ? window.textoError(error) : error.message);
    }
});

async function eliminar(id) {
    if (!(await window.confirmar('¿Eliminar esta cita?', { claseSi: 'btn-danger', botonSi: 'Sí, eliminar' }))) return;
    try {
        await window.api(`/api/citas/${id}`, { method: 'DELETE' });
        aviso('Cita eliminada.', 'success');
        await cargar();
    } catch (error) {
        aviso(window.textoError ? window.textoError(error) : error.message, 'danger');
    }
}

function aviso(texto, tipo) {
    divMensaje.textContent = texto;
    divMensaje.className = 'alert alert-' + tipo;
    divMensaje.classList.remove('d-none');
    setTimeout(() => divMensaje.classList.add('d-none'), 4000);
}

function avisoModal(texto, tipo) {
    cError.textContent = texto;
    cError.className = 'alert alert-' + (tipo || 'danger');
    cError.classList.remove('d-none');
    setTimeout(() => cError.classList.add('d-none'), 5000);
}

cargar();