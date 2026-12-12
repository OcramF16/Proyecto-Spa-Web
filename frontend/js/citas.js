// Citas conectadas a la API, con autocompletado de cliente y tratamiento.
const tabla = document.getElementById('tabla');
const btnNuevo = document.getElementById('btn-nuevo');
const modalEl = document.getElementById('modal');
const modalTitulo = document.getElementById('modal-titulo');
const form = document.getElementById('form');
const inputId = document.getElementById('item-id');
const inputCliBusq = document.getElementById('c-cliente-busqueda');
const inputCli = document.getElementById('c-cliente');
const listaClientes = document.getElementById('dl-clientes');
const inputTipo = document.getElementById('c-tipo');
const inputFecha = document.getElementById('c-fecha');
const inputHora = document.getElementById('c-hora');
const inputTratBusq = document.getElementById('c-tratamiento-busqueda');
const inputTrat = document.getElementById('c-tratamiento');
const listaTrat = document.getElementById('dl-tratamientos');
const inputVenta = document.getElementById('c-venta');
const inputEstado = document.getElementById('c-estado');
const inputPrecio = document.getElementById('c-precio');
const inputObs = document.getElementById('c-obs');
const divTrat = document.getElementById('div-tratamiento');
const divVenta = document.getElementById('div-venta');
const btnGuardar = document.getElementById('btn-guardar');
const divMensaje = document.getElementById('mensaje');
const modal = new bootstrap.Modal(modalEl);

let clientesMap = {};   // "María López (44444444444)" -> id
let tratMap = {};       // "Masaje Relajante" -> {id, precio}
let tratPrecios = {};   // id -> precio
let ventaData = {};     // id -> {precio, tratamiento_principal, texto}

async function cargarTodo() {
    const [clientes, tratamientos, ventas] = await Promise.all([
        window.api('/api/catalogos/clientes'),
        window.api('/api/catalogos/tratamientos'),
        window.api('/api/catalogos/ventas'),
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
    ventaData = {};
    inputVenta.innerHTML = '<option value="">-- Seleccione --</option>';
    ventas.forEach(v => {
        ventaData[v.id] = {
            precio: Number(v.precioVenta),
            tratamiento_principal: v.tratamiento_principal,
            texto: v.texto,
        };
        const op = document.createElement('option');
        op.value = v.id;
        op.textContent = v.texto;
        inputVenta.appendChild(op);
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
        aviso(error.message, 'danger');
    }
}

function actualizarPrecio() {
    let precio = 0;
    if (inputTipo.value === 'paquete' && inputVenta.value) {
        const v = ventaData[Number(inputVenta.value)];
        if (v && v.tratamiento_principal) {
            precio = tratPrecios[v.tratamiento_principal] || 0;
        }
    } else if (inputTrat.value) {
        precio = tratPrecios[Number(inputTrat.value)] || 0;
    }
    inputPrecio.value = precio.toFixed(2);
}

inputTipo.addEventListener('change', () => {
    if (inputTipo.value === 'paquete') {
        divTrat.classList.add('d-none');
        divVenta.classList.remove('d-none');
        inputTrat.value = '';
        inputTratBusq.value = '';
    } else {
        divTrat.classList.remove('d-none');
        divVenta.classList.add('d-none');
        inputVenta.value = '';
    }
    actualizarPrecio();
});

inputCliBusq.addEventListener('input', () => {
    inputCli.value = clientesMap[inputCliBusq.value] || '';
});

inputTratBusq.addEventListener('input', () => {
    const t = tratMap[inputTratBusq.value];
    inputTrat.value = t ? t.id : '';
    actualizarPrecio();
});

inputVenta.addEventListener('change', actualizarPrecio);

function limpiarFormulario() {
    form.reset();
    inputId.value = '';
    inputCli.value = '';
    inputCliBusq.value = '';
    inputTrat.value = '';
    inputTratBusq.value = '';
    inputVenta.value = '';
    inputTipo.value = 'individual';
    divTrat.classList.remove('d-none');
    divVenta.classList.add('d-none');
    inputPrecio.value = '0.00';
}

btnNuevo.addEventListener('click', async () => {
    modalTitulo.textContent = 'Nueva Cita';
    limpiarFormulario();
    const hoy = new Date().toISOString().split('T')[0];
    inputFecha.value = hoy;
    inputHora.value = '10:00';
    try { await cargarTodo(); } catch (e) { aviso(e.message, 'danger'); }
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
        inputHora.value = (c.horaCita || '').length >= 16 ? c.horaCita.substring(11, 16) : (c.horaCita || '');
        inputEstado.value = c.estado;
        inputObs.value = c.observaciones || '';
        if (c.idventa_paquete) {
            inputTipo.value = 'paquete';
            divTrat.classList.add('d-none');
            divVenta.classList.remove('d-none');
            inputVenta.value = c.idventa_paquete;
        } else {
            inputTipo.value = 'individual';
            const tratKey = Object.keys(tratMap).find(k => tratMap[k].id === c.tratamiento_idtratamiento);
            if (tratKey) { inputTratBusq.value = tratKey; inputTrat.value = tratMap[tratKey].id; }
        }
        actualizarPrecio();
        modal.show();
    } catch (error) {
        aviso(error.message, 'danger');
    }
}

btnGuardar.addEventListener('click', async (e) => {
    e.preventDefault();
    if (!inputFecha.value || !inputHora.value) { aviso('Fecha y hora son obligatorias.', 'danger'); return; }
    if (!inputCli.value) { aviso('Seleccione un cliente válido de la lista.', 'danger'); return; }

    const datos = {
        cliente_idcliente: Number(inputCli.value),
        fecha: inputFecha.value,
        horaCita: `${inputFecha.value}T${inputHora.value}`,
        estado: inputEstado.value,
        precioRegistrado: 0,
        observaciones: inputObs.value.trim() || null,
        idventa_paquete: null,
        tratamiento_idtratamiento: null,
    };

    if (inputTipo.value === 'paquete') {
        if (!inputVenta.value) { aviso('Seleccione una venta de paquete.', 'danger'); return; }
        const v = ventaData[Number(inputVenta.value)];
        if (!v || !v.tratamiento_principal) {
            aviso('La venta no tiene tratamiento asociado.', 'danger'); return;
        }
        datos.idventa_paquete = Number(inputVenta.value);
        datos.tratamiento_idtratamiento = v.tratamiento_principal;
    } else {
        if (!inputTrat.value) { aviso('Seleccione un tratamiento válido.', 'danger'); return; }
        datos.tratamiento_idtratamiento = Number(inputTrat.value);
    }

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
        const extra = error.campos ? ' ' + Object.values(error.campos)[0] : '';
        aviso(error.message + extra, 'danger');
    }
});

async function eliminar(id) {
    if (!confirm('¿Eliminar esta cita?')) return;
    try {
        await window.api(`/api/citas/${id}`, { method: 'DELETE' });
        aviso('Cita eliminada.', 'success');
        await cargar();
    } catch (error) {
        aviso(error.message, 'danger');
    }
}

function aviso(texto, tipo) {
    divMensaje.textContent = texto;
    divMensaje.className = 'alert alert-' + tipo;
    divMensaje.classList.remove('d-none');
    setTimeout(() => divMensaje.classList.add('d-none'), 4000);
}

cargar();