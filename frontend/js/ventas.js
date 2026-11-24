const tabla       = document.getElementById('tabla');
const btnNuevo    = document.getElementById('btn-nuevo');
const modalEl     = document.getElementById('modal');
const modalTitulo = document.getElementById('modal-titulo');
const form        = document.getElementById('form');
const inputId     = document.getElementById('item-id');
const inputCli    = document.getElementById('v-cliente');
const inputPaq    = document.getElementById('v-paquete');
const inputCompra = document.getElementById('v-compra');
const inputInicio = document.getElementById('v-inicio');
const inputFin    = document.getElementById('v-fin');
const inputPrecio = document.getElementById('v-precio');
const btnGuardar  = document.getElementById('btn-guardar');
const divMensaje  = document.getElementById('mensaje');
const modal       = new bootstrap.Modal(modalEl);

function precioTrat(tid) {
  const t = window.datos.tratamientos.find(x => x.idtratamiento === tid);
  if (!t) return 0;
  let mat = 0;
  t.materiales.forEach(m => {
    const mm = window.datos.materiales.find(x => x.idmaterial === m.idmaterial);
    if (mm) mat += mm.precioUnidad * m.cantidad;
  });
  let mo = 0;
  if (t.personal.length > 0) {
    const tarifas = t.personal.map(pid => {
      const p = window.datos.personal.find(x => x.idEmpleado === pid);
      return p ? p.tarifaHora : 0;
    });
    mo = (t.duracionMinutos / 60) * (tarifas.reduce((a,b)=>a+b,0)/tarifas.length);
  }
  return mat + mo;
}

function precioPaquete(pid) {
  const pq = window.datos.paquetes.find(p => p.idpaquete === pid);
  if (!pq) return 0;
  return pq.tratamientos.reduce((acc, tid) => acc + precioTrat(tid), 0);
}

function cargar() {
  tabla.innerHTML = '';
  const items = window.datos.ventas;
  if (items.length === 0) {
    tabla.innerHTML = `<tr><td colspan="7" class="text-center text-muted py-3">No hay ventas.</td></tr>`;
    return;
  }
  items.forEach(function (v) {
    const cli = window.datos.clientes.find(x => x.idcliente === v.cliente_idcliente);
    const pq = window.datos.paquetes.find(p => p.idpaquete === v.paquete_idpaquete);
    const fila = document.createElement('tr');
    fila.innerHTML = `
      <td>${v.fechaCompra}</td>
      <td>${cli ? cli.nombreCliente : '-'}</td>
      <td>${pq ? pq.nombrePaquete : '-'}</td>
      <td>${v.fechaInicio}</td>
      <td>${v.fechaFin}</td>
      <td>$${Number(v.precioVenta).toFixed(2)}</td>
      <td class="text-end">
        <button class="btn btn-sm btn-outline-primary btn-editar" data-id="${v.idventa_paquete}">Editar</button>
        <button class="btn btn-sm btn-outline-danger btn-eliminar" data-id="${v.idventa_paquete}">Eliminar</button>
      </td>`;
    tabla.appendChild(fila);
  });
  document.querySelectorAll('.btn-editar').forEach(btn =>
    btn.addEventListener('click', () => abrirEditar(Number(btn.dataset.id))));
  document.querySelectorAll('.btn-eliminar').forEach(btn =>
    btn.addEventListener('click', () => eliminar(Number(btn.dataset.id))));
}

function llenarCombos() {
  inputCli.innerHTML = '';
  window.datos.clientes.forEach(c => {
    const op = document.createElement('option');
    op.value = c.idcliente;
    op.textContent = c.nombreCliente;
    inputCli.appendChild(op);
  });
  inputPaq.innerHTML = '';
  window.datos.paquetes.forEach(p => {
    const op = document.createElement('option');
    op.value = p.idpaquete;
    op.textContent = p.nombrePaquete;
    inputPaq.appendChild(op);
  });
}

inputPaq.addEventListener('change', actualizarPrecio);

function actualizarPrecio() {
  inputPrecio.value = precioPaquete(Number(inputPaq.value)).toFixed(2);
}

btnNuevo.addEventListener('click', function () {
  modalTitulo.textContent = 'Nueva Venta';
  form.reset();
  inputId.value = '';
  llenarCombos();
  const hoy = new Date().toISOString().split('T')[0];
  inputCompra.value = hoy;
  inputInicio.value = hoy;
  actualizarPrecio();
  modal.show();
});

function abrirEditar(id) {
  const item = window.datos.ventas.find(v => v.idventa_paquete === id);
  if (!item) return;
  modalTitulo.textContent = 'Editar Venta';
  inputId.value = item.idventa_paquete;
  llenarCombos();
  inputCli.value = item.cliente_idcliente;
  inputPaq.value = item.paquete_idpaquete;
  inputCompra.value = item.fechaCompra;
  inputInicio.value = item.fechaInicio;
  inputFin.value = item.fechaFin;
  actualizarPrecio();
  modal.show();
}

btnGuardar.addEventListener('click', function (e) {
  e.preventDefault();
  if (!inputCompra.value || !inputInicio.value || !inputFin.value) {
    alert('Todas las fechas son obligatorias');
    return;
  }
  const id = inputId.value;
  const datos = {
    cliente_idcliente: Number(inputCli.value),
    paquete_idpaquete: Number(inputPaq.value),
    fechaCompra: inputCompra.value,
    fechaInicio: inputInicio.value,
    fechaFin: inputFin.value,
    precioVenta: Number(inputPrecio.value)
  };
  if (id === '') {
    datos.idventa_paquete = window.datos.siguienteIdVenta++;
    window.datos.ventas.push(datos);
    mostrarMensaje('Venta creada correctamente.', 'success');
  } else {
    const i = window.datos.ventas.findIndex(v => v.idventa_paquete === Number(id));
    if (i !== -1) {
      datos.idventa_paquete = Number(id);
      window.datos.ventas[i] = datos;
      mostrarMensaje('Venta actualizada.', 'success');
    }
  }
  modal.hide(); cargar();
});

function eliminar(id) {
  if (!confirm('¿Eliminar esta venta?')) return;
  window.datos.ventas = window.datos.ventas.filter(v => v.idventa_paquete !== id);
  mostrarMensaje('Venta eliminada.', 'success');
  cargar();
}

function mostrarMensaje(t, tipo) {
  divMensaje.textContent = t;
  divMensaje.className = 'alert alert-' + tipo;
  divMensaje.classList.remove('d-none');
  setTimeout(() => divMensaje.classList.add('d-none'), 3000);
}

cargar();