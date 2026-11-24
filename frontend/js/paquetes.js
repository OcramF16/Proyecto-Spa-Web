const tabla       = document.getElementById('tabla');
const btnNuevo    = document.getElementById('btn-nuevo');
const modalEl     = document.getElementById('modal');
const modalTitulo = document.getElementById('modal-titulo');
const form        = document.getElementById('form');
const inputId     = document.getElementById('item-id');
const inputNombre = document.getElementById('pq-nombre');
const inputDesc   = document.getElementById('pq-descripcion');
const listDisp    = document.getElementById('lista-disponibles');
const listIncl    = document.getElementById('lista-incluidos');
const btnAgregar  = document.getElementById('btn-agregar');
const btnQuitar   = document.getElementById('btn-quitar');
const spanDur     = document.getElementById('dur-total');
const spanPrecio  = document.getElementById('precio-total');
const btnGuardar  = document.getElementById('btn-guardar');
const divMensaje  = document.getElementById('mensaje');
const modal       = new bootstrap.Modal(modalEl);

function cargar() {
  tabla.innerHTML = '';
  const items = window.datos.paquetes;
  if (items.length === 0) {
    tabla.innerHTML = `<tr><td colspan="5" class="text-center text-muted py-3">No hay paquetes.</td></tr>`;
    return;
  }
  items.forEach(function (p) {
    const nombres = p.tratamientos.map(tid => {
      const t = window.datos.tratamientos.find(x => x.idtratamiento === tid);
      return t ? t.nombreTratamiento : '';
    }).join(', ');
    let dur = 0, precio = 0;
    p.tratamientos.forEach(tid => {
      const t = window.datos.tratamientos.find(x => x.idtratamiento === tid);
      if (t) {
        dur += t.duracionMinutos;
        precio += calcularPrecioTrat(tid);
      }
    });
    const fila = document.createElement('tr');
    fila.innerHTML = `
      <td>${p.nombrePaquete}</td>
      <td>${nombres}</td>
      <td>${dur} min</td>
      <td>$${precio.toFixed(2)}</td>
      <td class="text-end">
        <button class="btn btn-sm btn-outline-primary btn-editar" data-id="${p.idpaquete}">Editar</button>
        <button class="btn btn-sm btn-outline-danger btn-eliminar" data-id="${p.idpaquete}">Eliminar</button>
      </td>`;
    tabla.appendChild(fila);
  });
  document.querySelectorAll('.btn-editar').forEach(btn =>
    btn.addEventListener('click', () => abrirEditar(Number(btn.dataset.id))));
  document.querySelectorAll('.btn-eliminar').forEach(btn =>
    btn.addEventListener('click', () => eliminar(Number(btn.dataset.id))));
}

function calcularPrecioTrat(tid) {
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

function llenarListas(seleccionados) {
  listDisp.innerHTML = '';
  listIncl.innerHTML = '';
  window.datos.tratamientos.forEach(t => {
    const inSel = seleccionados.includes(t.idtratamiento);
    const op = document.createElement('option');
    op.value = t.idtratamiento;
    op.textContent = `${t.nombreTratamiento} (${t.duracionMinutos}min)`;
    if (inSel) listIncl.appendChild(op);
    else listDisp.appendChild(op);
  });
  actualizarTotales();
}

function actualizarTotales() {
  let dur = 0, precio = 0;
  Array.from(listIncl.options).forEach(op => {
    const tid = Number(op.value);
    const t = window.datos.tratamientos.find(x => x.idtratamiento === tid);
    if (t) {
      dur += t.duracionMinutos;
      precio += calcularPrecioTrat(tid);
    }
  });
  spanDur.textContent = dur;
  spanPrecio.textContent = '$' + precio.toFixed(2);
  validar();
}

btnAgregar.addEventListener('click', () => {
  Array.from(listDisp.selectedOptions).forEach(op => listIncl.appendChild(op));
  actualizarTotales();
});

btnQuitar.addEventListener('click', () => {
  Array.from(listIncl.selectedOptions).forEach(op => listDisp.appendChild(op));
  actualizarTotales();
});

btnNuevo.addEventListener('click', function () {
  modalTitulo.textContent = 'Nuevo Paquete';
  form.reset();
  inputId.value = '';
  llenarListas([]);
  btnGuardar.disabled = true;
  modal.show();
});

function abrirEditar(id) {
  const item = window.datos.paquetes.find(p => p.idpaquete === id);
  if (!item) return;
  modalTitulo.textContent = 'Editar Paquete';
  inputId.value = item.idpaquete;
  inputNombre.value = item.nombrePaquete;
  inputDesc.value = item.descripcion || '';
  llenarListas(item.tratamientos);
  btnGuardar.disabled = false;
  modal.show();
}

inputNombre.addEventListener('input', validar);

function validar() {
  const ok = inputNombre.value.trim().length >= 2 && listIncl.options.length > 0;
  btnGuardar.disabled = !ok;
  return ok;
}

btnGuardar.addEventListener('click', function (e) {
  e.preventDefault();
  if (!validar()) return;
  const tratamientos = Array.from(listIncl.options).map(op => Number(op.value));
  const id = inputId.value;
  const datos = {
    nombrePaquete: inputNombre.value.trim(),
    descripcion: inputDesc.value.trim() || null,
    tratamientos: tratamientos
  };
  if (id === '') {
    datos.idpaquete = window.datos.siguienteIdPaquete++;
    window.datos.paquetes.push(datos);
    mostrarMensaje('Paquete creado correctamente.', 'success');
  } else {
    const i = window.datos.paquetes.findIndex(p => p.idpaquete === Number(id));
    if (i !== -1) {
      datos.idpaquete = Number(id);
      window.datos.paquetes[i] = datos;
      mostrarMensaje('Paquete actualizado.', 'success');
    }
  }
  modal.hide(); cargar();
});

function eliminar(id) {
  const item = window.datos.paquetes.find(p => p.idpaquete === id);
  if (!item) return;
  if (!confirm(`¿Eliminar el paquete ${item.nombrePaquete}?`)) return;
  window.datos.paquetes = window.datos.paquetes.filter(p => p.idpaquete !== id);
  mostrarMensaje('Paquete eliminado.', 'success');
  cargar();
}

function mostrarMensaje(t, tipo) {
  divMensaje.textContent = t;
  divMensaje.className = 'alert alert-' + tipo;
  divMensaje.classList.remove('d-none');
  setTimeout(() => divMensaje.classList.add('d-none'), 3000);
}

cargar();