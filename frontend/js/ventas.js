// Ventas de paquete conectadas a la API (transacción atómica: descuenta stock y crea citas).
const tabla = document.getElementById('tabla');
const btnNuevo = document.getElementById('btn-nuevo');
const modalEl = document.getElementById('modal');
const modalTitulo = document.getElementById('modal-titulo');
const form = document.getElementById('form');
const inputId = document.getElementById('item-id');
const inputCliBusq = document.getElementById('v-cliente-busqueda');
const inputCli = document.getElementById('v-cliente');
const listaClientes = document.getElementById('dl-clientes-venta');
const inputPaq = document.getElementById('v-paquete');
const inputCompra = document.getElementById('v-compra');
const inputInicio = document.getElementById('v-inicio');
const inputFin = document.getElementById('v-fin');
const inputPrecio = document.getElementById('v-precio');
const btnGuardar = document.getElementById('btn-guardar');
const divMensaje = document.getElementById('mensaje');
const vError = document.getElementById('v-error');
const modal = new bootstrap.Modal(modalEl);

let clientesMap = {};
let paquetesMap = {};

async function cargarCombos() {
    const [clientes, paquetes] = await Promise.all([
        window.api('/api/catalogos/clientes'),
        window.api('/api/catalogos/paquetes'),
    ]);
    clientesMap = {}; listaClientes.innerHTML = '';
    clientes.forEach(c => {
        const key = `${c.texto} (${c.dni})`;
        clientesMap[key] = c.id;
        const op = document.createElement('option');
        op.value = key;
        listaClientes.appendChild(op);
    });
    paquetesMap = {};
    inputPaq.innerHTML = '<option value="">-- Seleccione --</option>';
    paquetes.forEach(p => {
        paquetesMap[p.id] = Number(p.precio);
        const op = document.createElement('option');
        op.value = p.id;
        op.textContent = `${p.texto} ($${Number(p.precio).toFixed(2)})`;
        inputPaq.appendChild(op);
    });
}

async function cargar() {
    tabla.innerHTML = '';
    try {
        const items = await window.api('/api/venta_paquete');
        if (items.length === 0) {
            tabla.innerHTML = `<tr><td colspan="7" class="text-center text-muted py-3">No hay ventas.</td></tr>`;
            return;
        }
        items.forEach(v => {
            const fila = document.createElement('tr');
            fila.innerHTML = `
                <td>${window.esc(v.fechaCompra)}</td>
                <td>${window.esc(v.nombreCliente)}</td>
                <td>${window.esc(v.nombrePaquete)}</td>
                <td>${window.esc(v.fechaInicio)}</td>
                <td>${window.esc(v.fechaFin)}</td>
                <td>$${Number(v.precioVenta).toFixed(2)}</td>
                <td class="text-end">
                    <button class="btn btn-sm btn-outline-primary" data-editar="${v.idventa_paquete}">${t('editar')}</button>
                    <button class="btn btn-sm btn-outline-danger" data-eliminar="${v.idventa_paquete}">${t('eliminar')}</button>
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

inputCliBusq.addEventListener('input', () => {
    inputCli.value = clientesMap[inputCliBusq.value] || '';
});

inputPaq.addEventListener('change', () => {
    const id = Number(inputPaq.value);
    inputPrecio.value = (paquetesMap[id] || 0).toFixed(2);
});

btnNuevo.addEventListener('click', async () => {
    modalTitulo.textContent = 'Nueva Venta';
    form.reset();
    inputId.value = '';
    inputCli.value = '';
    inputCliBusq.value = '';
    inputPaq.value = '';
    inputPrecio.value = '0.00';
    vError.classList.add('d-none');
    const hoy = new Date().toISOString().split('T')[0];
    inputCompra.value = hoy;
    inputInicio.value = hoy;
    inputFin.value = hoy;
    try { await cargarCombos(); } catch (e) { aviso(e.message, 'danger'); }
    modal.show();
});

async function abrirEditar(id) {
    try {
        await cargarCombos();
        const v = await window.api(`/api/venta_paquete/${id}`);
        modalTitulo.textContent = 'Editar Venta';
        inputId.value = v.idventa_paquete;
        const key = Object.keys(clientesMap).find(k => clientesMap[k] === v.cliente_idcliente);
        inputCliBusq.value = key || '';
        inputCli.value = v.cliente_idcliente;
        inputPaq.value = v.paquete_idpaquete;
        inputCompra.value = v.fechaCompra;
        inputInicio.value = v.fechaInicio;
        inputFin.value = v.fechaFin;
        inputPrecio.value = Number(v.precioVenta).toFixed(2);
        vError.classList.add('d-none');
        modal.show();
    } catch (error) {
        aviso(error.message, 'danger');
    }
}

btnGuardar.addEventListener('click', async (e) => {
    e.preventDefault();
    if (!inputCompra.value || !inputInicio.value || !inputFin.value) {
        avisoModal('Todas las fechas son obligatorias.'); return;
    }
    if (!inputCli.value) { avisoModal('Seleccione un cliente de la lista.'); return; }
    if (!inputPaq.value) { avisoModal('Seleccione un paquete.'); return; }

    const datos = {
        cliente_idcliente: Number(inputCli.value),
        paquete_idpaquete: Number(inputPaq.value),
        fechaCompra: inputCompra.value,
        fechaInicio: inputInicio.value,
        fechaFin: inputFin.value,
        precioVenta: Number(inputPrecio.value || 0),
    };

    try {
        if (inputId.value === '') {
            await window.api('/api/venta_paquete', { method: 'POST', body: JSON.stringify(datos) });
            aviso('Venta creada y citas generadas.', 'success');
        } else {
            await window.api(`/api/venta_paquete/${inputId.value}`, { method: 'PUT', body: JSON.stringify(datos) });
            aviso('Venta actualizada.', 'success');
        }
        modal.hide();
        await cargar();
    } catch (error) {
        const extra = error.campos ? ' ' + Object.values(error.campos)[0] : '';
        avisoModal(error.message + extra);
    }
});

async function eliminar(id) {
    const ok = await window.confirmar(
        '¿Eliminar esta venta? Se eliminarán también las citas asociadas.',
        { titulo: 'Eliminar venta', claseSi: 'btn-danger', botonSi: 'Sí, eliminar' }
    );
    if (!ok) return;
    try {
        await window.api(`/api/venta_paquete/${id}`, { method: 'DELETE' });
        aviso('Venta eliminada.', 'success');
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

function avisoModal(texto) {
    vError.textContent = texto;
    vError.className = 'alert alert-danger';
    vError.classList.remove('d-none');
    setTimeout(() => vError.classList.add('d-none'), 5000);
}

cargar();