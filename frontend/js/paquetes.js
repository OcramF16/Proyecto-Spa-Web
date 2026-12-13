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

let tratamientosCache = [];
let paquetesCache = [];

async function cargar() {
  tabla.innerHTML = '';
  try {
    const resultados = await Promise.all([
      window.api('/api/paquetes'),
      window.api('/api/tratamientos')
    ]);
    paquetesCache = resultados[0];
    tratamientosCache = resultados[1];

    if (paquetesCache.length === 0) {
      tabla.innerHTML = `<tr><td colspan="5" class="text-center text-muted py-3">No hay paquetes.</td></tr>`;
      return;
    }
    paquetesCache.forEach(function (p) {
      const nombres = p.tratamientos.map(t => t.nombreTratamiento).join(', ');
      const fila = document.createElement('tr');
      fila.innerHTML = `
        <td>${window.esc(p.nombrePaquete)}</td>
        <td>${window.esc(nombres)}</td>
        <td>${p.duracionTotalMinutos} min</td>
        <td>$${Number(p.precio).toFixed(2)}</td>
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
  } catch (error) {
    mostrarMensaje(window.textoError(error), 'danger');
  }
}

function llenarListas(seleccionados) {
  listDisp.innerHTML = '';
  listIncl.innerHTML = '';
  tratamientosCache.forEach(t => {
    const op = document.createElement('option');
    op.value = t.idtratamiento;
    op.textContent = `${t.nombreTratamiento} (${t.duracionMinutos}min - $${Number(t.precio).toFixed(2)})`;
    if (seleccionados.includes(t.idtratamiento)) listIncl.appendChild(op);
    else listDisp.appendChild(op);
  });
  actualizarTotales();
}

function actualizarTotales() {
  let dur = 0, precio = 0;
  Array.from(listIncl.options).forEach(op => {
    const t = tratamientosCache.find(x => x.idtratamiento === Number(op.value));
    if (t) {
      dur += Number(t.duracionMinutos);
      precio += Number(t.precio);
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
  const item = paquetesCache.find(p => p.idpaquete === id);
  if (!item) return;
  modalTitulo.textContent = 'Editar Paquete';
  inputId.value = item.idpaquete;
  inputNombre.value = item.nombrePaquete;
  inputDesc.value = item.descripcion || '';
  llenarListas(item.tratamientos.map(t => t.idtratamiento));
  btnGuardar.disabled = false;
  modal.show();
}

inputNombre.addEventListener('input', validar);

function validar() {
  const ok = inputNombre.value.trim().length >= 2 && listIncl.options.length > 0;
  btnGuardar.disabled = !ok;
  return ok;
}

btnGuardar.addEventListener('click', async function (e) {
  e.preventDefault();
  if (!validar()) return;

  const tratamientos = Array.from(listIncl.options).map(op => Number(op.value));
  const id = inputId.value;
  const datos = {
    nombrePaquete: inputNombre.value.trim(),
    descripcion: inputDesc.value.trim() || null,
    tratamientos: tratamientos
  };

  btnGuardar.disabled = true;
  try {
    if (id === '') {
      await window.api('/api/paquetes', { method: 'POST', body: JSON.stringify(datos) });
      mostrarMensaje('Paquete creado correctamente.', 'success');
    } else {
      await window.api('/api/paquetes/' + id, { method: 'PUT', body: JSON.stringify(datos) });
      mostrarMensaje('Paquete actualizado correctamente.', 'success');
    }
    modal.hide();
    cargar();
  } catch (error) {
    mostrarMensaje(window.textoError(error), 'danger');
    btnGuardar.disabled = false;
  }
});

async function eliminar(id) {
  if (!confirm('¿Eliminar este paquete?')) return;
  try {
    await window.api('/api/paquetes/' + id, { method: 'DELETE' });
    mostrarMensaje('Paquete eliminado correctamente.', 'success');
    cargar();
  } catch (error) {
    mostrarMensaje(window.textoError(error), 'danger');
  }
}

function mostrarMensaje(texto, tipo) {
  divMensaje.textContent = texto;
  divMensaje.className = 'alert alert-' + tipo;
  divMensaje.classList.remove('d-none');
  setTimeout(() => divMensaje.classList.add('d-none'), 4000);
}

cargar();
