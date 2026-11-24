const tabla       = document.getElementById('tabla');
const btnNuevo    = document.getElementById('btn-nuevo');
const modalEl     = document.getElementById('modal');
const modalTitulo = document.getElementById('modal-titulo');
const form        = document.getElementById('form');
const inputId     = document.getElementById('item-id');
const inputCli    = document.getElementById('c-cliente');
const inputTipo   = document.getElementById('c-tipo');
const inputFecha  = document.getElementById('c-fecha');
const inputHora   = document.getElementById('c-hora');
const inputTrat   = document.getElementById('c-tratamiento');
const inputVenta  = document.getElementById('c-venta');
const inputEstado = document.getElementById('c-estado');
const inputPrecio = document.getElementById('c-precio');
const inputObs    = document.getElementById('c-obs');
const divTrat     = document.getElementById('div-tratamiento');
const divVenta    = document.getElementById('div-venta');
const btnGuardar  = document.getElementById('btn-guardar');
const divMensaje  = document.getElementById('mensaje');
const modal       = new bootstrap.Modal(modalEl);

function formatearFecha(fechaISO) {
  if (!fechaISO) return '-';
  const [y, m, d] = fechaISO.split('-');
  return `${d}/${m}/${y}`;
}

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
  const items = window.datos.citas;
  if (items.length === 0) {
    tabla.innerHTML = `<tr><td colspan="7" class="text-center text-muted py-3">No hay citas.</td></tr>`;
    return;
  }
  items.forEach(function (c) {
    const cli = window.datos.clientes.find(x => x.idcliente === c.cliente_idcliente);
    let servicio = '';
    if (c.idventa_paquete) {
      const v = window.datos.ventas.find(x => x.idventa_paquete === c.idventa_paquete);
      const pq = v ? window.datos.paquetes.find(p => p.idpaquete === v.paquete_idpaquete) : null;
      servicio = pq ? 'Paquete: ' + pq.nombrePaquete : '-';
    } else {
      const t = window.datos.tratamientos.find(x => x.idtratamiento === c.tratamiento_idtratamiento);
      servicio = t ? t.nombreTratamiento : '-';
    }
    const fila = document.createElement('tr');
    fila.innerHTML = `
      <td>${formatearFecha(c.fecha)}</td>
      <td>${c.horaCita}</td>
      <td>${cli ? cli.nombreCliente : '-'}</td>
      <td>${servicio}</td>
      <td>$${Number(c.precioRegistrado).toFixed(2)}</td>
      <td>${c.estado}</td>
      <td class="text-end">
        <button class="btn btn-sm btn-outline-primary btn-editar" data-id="${c.idSolicitud}">Editar</button>
        <button class="btn btn-sm btn-outline-danger btn-eliminar" data-id="${c.idSolicitud}">Eliminar</button>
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
  inputTrat.innerHTML = '';
  window.datos.tratamientos.forEach(t => {
    const op = document.createElement('option');
    op.value = t.idtratamiento;
    op.textContent = t.nombreTratamiento;
    inputTrat.appendChild(op);
  });
  inputVenta.innerHTML = '';
  window.datos.ventas.forEach(v => {
    const cli = window.datos.clientes.find(x => x.idcliente === v.cliente_idcliente);
    const pq = window.datos.paquetes.find(p => p.idpaquete === v.paquete_idpaquete);
    const op = document.createElement('option');
    op.value = v.idventa_paquete;
    op.textContent = `Venta #${v.idventa_paquete} - ${cli ? cli.nombreCliente : '?'} (${pq ? pq.nombrePaquete : '?'})`;
    inputVenta.appendChild(op);
  });
}

inputTipo.addEventListener('change', () => {
  if (inputTipo.value === 'paquete') {
    divTrat.classList.add('d-none');
    divVenta.classList.remove('d-none');
  } else {
    divTrat.classList.remove('d-none');
    divVenta.classList.add('d-none');
  }
  actualizarPrecio();
});

inputTrat.addEventListener('change', actualizarPrecio);
inputVenta.addEventListener('change', actualizarPrecio);

function actualizarPrecio() {
  let precio = 0;
  if (inputTipo.value === 'paquete' && inputVenta.value) {
    const v = window.datos.ventas.find(x => x.idventa_paquete === Number(inputVenta.value));
    if (v) precio = precioPaquete(v.paquete_idpaquete);
  } else if (inputTrat.value) {
    precio = precioTrat(Number(inputTrat.value));
  }
  inputPrecio.value = precio.toFixed(2);
}

btnNuevo.addEventListener('click', function () {
  modalTitulo.textContent = 'Nueva Cita';
  form.reset();
  inputId.value = '';
  llenarCombos();
  inputTipo.value = 'individual';
  divTrat.classList.remove('d-none');
  divVenta.classList.add('d-none');
  actualizarPrecio();
  modal.show();
});

function abrirEditar(id) {
  const item = window.datos.citas.find(c => c.idSolicitud === id);
  if (!item) return;
  modalTitulo.textContent = 'Editar Cita';
  inputId.value = item.idSolicitud;
  llenarCombos();
  inputCli.value = item.cliente_idcliente;
  inputFecha.value = item.fecha;
  inputHora.value = item.horaCita;
  inputEstado.value = item.estado;
  inputObs.value = item.observaciones || '';
  if (item.idventa_paquete) {
    inputTipo.value = 'paquete';
    divTrat.classList.add('d-none');
    divVenta.classList.remove('d-none');
    inputVenta.value = item.idventa_paquete;
  } else {
    inputTipo.value = 'individual';
    divTrat.classList.remove('d-none');
    divVenta.classList.add('d-none');
    inputTrat.value = item.tratamiento_idtratamiento;
  }
  actualizarPrecio();
  modal.show();
}

btnGuardar.addEventListener('click', function (e) {
  e.preventDefault();
  const fecha = inputFecha.value;
  const hora = inputHora.value;
  if (!fecha || !hora) { alert('Fecha y hora son obligatorias.'); return; }

  const id = inputId.value;

  // Solo en creación: no permitir fechas en el pasado
  if (id === '') {
    const fechaCita = new Date(fecha + 'T' + hora);
    const ahora = new Date();
    if (fechaCita < ahora) {
      alert('No se puede agendar una cita en una fecha/hora pasada.');
      return;
    }
  }

  const datos = {
    cliente_idcliente: Number(inputCli.value),
    fecha: fecha,
    horaCita: hora,
    estado: inputEstado.value,
    precioRegistrado: Number(inputPrecio.value),
    observaciones: inputObs.value.trim() || null
  };

  if (inputTipo.value === 'paquete') {
    if (!inputVenta.value) { alert('Seleccione una venta.'); return; }
    datos.idventa_paquete = Number(inputVenta.value);
    const v = window.datos.ventas.find(x => x.idventa_paquete === datos.idventa_paquete);
    const pq = window.datos.paquetes.find(p => p.idpaquete === v.paquete_idpaquete);
    datos.tratamiento_idtratamiento = pq.tratamientos[0];
  } else {
    if (!inputTrat.value) { alert('Seleccione un tratamiento.'); return; }
    datos.tratamiento_idtratamiento = Number(inputTrat.value);
    datos.idventa_paquete = null;
  }

  if (id === '') {
    datos.idSolicitud = window.datos.siguienteIdCita++;
    window.datos.citas.push(datos);
    mostrarMensaje('Cita creada correctamente.', 'success');
  } else {
    const i = window.datos.citas.findIndex(c => c.idSolicitud === Number(id));
    if (i !== -1) {
      datos.idSolicitud = Number(id);
      window.datos.citas[i] = datos;
      mostrarMensaje('Cita actualizada.', 'success');
    }
  }
  modal.hide(); cargar();
});

function eliminar(id) {
  const item = window.datos.citas.find(c => c.idSolicitud === id);
  if (!item) return;
  if (!confirm('¿Eliminar esta cita?')) return;
  window.datos.citas = window.datos.citas.filter(c => c.idSolicitud !== id);
  mostrarMensaje('Cita eliminada.', 'success');
  cargar();
}

function mostrarMensaje(t, tipo) {
  divMensaje.textContent = t;
  divMensaje.className = 'alert alert-' + tipo;
  divMensaje.classList.remove('d-none');
  setTimeout(() => divMensaje.classList.add('d-none'), 3000);
}

cargar();