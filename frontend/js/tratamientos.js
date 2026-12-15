const tabla       = document.getElementById('tabla');
const btnNuevo    = document.getElementById('btn-nuevo');
const modalEl     = document.getElementById('modal');
const modalTitulo = document.getElementById('modal-titulo');
const form        = document.getElementById('form');
const inputId     = document.getElementById('item-id');
const inputNombre = document.getElementById('t-nombre');
const inputCat    = document.getElementById('t-categoria');
const inputDesc   = document.getElementById('t-descripcion');
const inputDur    = document.getElementById('t-duracion');
const inputFrec   = document.getElementById('t-frecuencia');
const listaMat    = document.getElementById('lista-materiales');
const listaPer    = document.getElementById('lista-personal');
const spanPrecio  = document.getElementById('precio-calculado');
const btnGuardar  = document.getElementById('btn-guardar');
const divMensaje  = document.getElementById('mensaje');
const modal       = new bootstrap.Modal(modalEl);

let categoriasCache = [];
let materialesCache = [];
let personalCache = [];
let tratamientosCache = [];

async function cargar() {
  tabla.innerHTML = '';
  try {
    const resultados = await Promise.all([
      window.api('/api/tratamientos'),
      window.api('/api/categorias'),
      window.api('/api/materiales'),
      window.api('/api/personal')
    ]);
    tratamientosCache = resultados[0];
    categoriasCache = resultados[1];
    materialesCache = resultados[2];
    personalCache = resultados[3];

    if (tratamientosCache.length === 0) {
      tabla.innerHTML = `<tr><td colspan="6" class="text-center text-muted py-3">No hay tratamientos.</td></tr>`;
      return;
    }
    tratamientosCache.forEach(function (t) {
      const fila = document.createElement('tr');
      fila.innerHTML = `
        <td>${window.esc(t.nombreTratamiento)}</td>
        <td>${window.esc(t.nombreCategoria)}</td>
        <td>${t.duracionMinutos} min</td>
        <td>${t.materiales.length}</td>
        <td>${t.personal.length}</td>
        <td>$${Number(t.precio).toFixed(2)}</td>
        <td class="text-end">
          <button class="btn btn-sm btn-outline-primary btn-editar" data-id="${t.idtratamiento}">Editar</button>
          <button class="btn btn-sm btn-outline-danger btn-eliminar" data-id="${t.idtratamiento}">Eliminar</button>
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

function llenarFormulario(item) {
  inputCat.innerHTML = '';
  categoriasCache.forEach(c => {
    const op = document.createElement('option');
    op.value = c.codCategoria;
    op.textContent = c.nombreCategoria;
    inputCat.appendChild(op);
  });

  listaMat.innerHTML = '';
  materialesCache.forEach(m => {
    const seleccionado = item && item.materiales.find(x => x.idmaterial === m.idmaterial);
    const cant = seleccionado ? seleccionado.cantidadNecesaria : 1;
    const div = document.createElement('div');
    div.className = 'form-check mb-1';
    div.innerHTML = `
      <input class="form-check-input mat-check" type="checkbox" value="${m.idmaterial}" ${seleccionado ? 'checked' : ''}>
      <label class="form-check-label">${window.esc(m.nombreMaterial)} ($${Number(m.precioUnidad).toFixed(2)}/ ${window.esc(m.unidad)})</label>
      <input type="number" class="form-control form-control-sm d-inline-block mat-cant"
             style="width:80px;" value="${cant}" min="0.001" step="0.001" data-mat="${m.idmaterial}">`;
    listaMat.appendChild(div);
  });

  listaPer.innerHTML = '';
  personalCache.filter(p => p.tipoEmpleado === 'fijo').forEach(p => {
    const seleccionado = item && item.personal.some(x => x.idEmpleado === p.idEmpleado);
    const div = document.createElement('div');
    div.className = 'form-check';
    div.innerHTML = `
      <input class="form-check-input per-check" type="checkbox" value="${p.idEmpleado}" ${seleccionado ? 'checked' : ''}>
      <label class="form-check-label">${window.esc(p.nombreEmpleado)}</label>`;
    listaPer.appendChild(div);
  });

  document.querySelectorAll('.mat-check, .mat-cant, .per-check').forEach(el =>
    el.addEventListener('change', actualizarPrecio));
  document.querySelectorAll('.mat-cant').forEach(el =>
    el.addEventListener('input', actualizarPrecio));

  if (item) inputCat.value = item.categoria_codCategoria;
  actualizarPrecio();
}

function actualizarPrecio() {
  let total = 0;
  document.querySelectorAll('.mat-check:checked').forEach(chk => {
    const mid = Number(chk.value);
    const cant = Number(document.querySelector(`.mat-cant[data-mat="${mid}"]`).value) || 0;
    const m = materialesCache.find(x => x.idmaterial === mid);
    if (m) total += Number(m.precioUnidad) * cant;
  });
  spanPrecio.textContent = '$' + total.toFixed(2);
  validar();
}

btnNuevo.addEventListener('click', function () {
  modalTitulo.textContent = 'Nuevo Tratamiento';
  form.reset();
  inputId.value = '';
  inputFrec.value = 0;
  llenarFormulario(null);
  btnGuardar.disabled = true;
  limpiarValidaciones();
  modal.show();
});

function abrirEditar(id) {
  const item = tratamientosCache.find(t => t.idtratamiento === id);
  if (!item) return;
  modalTitulo.textContent = 'Editar Tratamiento';
  inputId.value = item.idtratamiento;
  inputNombre.value = item.nombreTratamiento;
  inputDesc.value = item.descripcion || '';
  inputDur.value = item.duracionMinutos;
  inputFrec.value = item.frecuenciaMensual;
  llenarFormulario(item);
  btnGuardar.disabled = false;
  limpiarValidaciones();
  modal.show();
}

[inputNombre, inputDur, inputFrec].forEach(i => i.addEventListener('input', validar));

function validar() {
  let valido = true;
  const nombreOk = inputNombre.value.trim().length >= 2;
  const durOk = inputDur.value.trim() !== '' && Number(inputDur.value) >= 1 && Number(inputDur.value) <= 1440;
  const frecOk = inputFrec.value.trim() !== '' && Number(inputFrec.value) >= 0 && Number(inputFrec.value) <= 31;
  const catOk = inputCat.value !== '';

  inputNombre.classList.toggle('is-invalid', !nombreOk && inputNombre.value.trim().length > 0);
  inputDur.classList.toggle('is-invalid', !durOk && inputDur.value.trim().length > 0);
  inputFrec.classList.toggle('is-invalid', !frecOk && inputFrec.value.trim().length > 0);

  if (!nombreOk || !durOk || !frecOk || !catOk) valido = false;
  btnGuardar.disabled = !valido;
  return valido;
}

function limpiarValidaciones() {
  [inputNombre, inputDur, inputFrec].forEach(i => i.classList.remove('is-invalid'));
}

btnGuardar.addEventListener('click', async function (e) {
  e.preventDefault();
  if (!validar()) return;

  const materiales = [];
  document.querySelectorAll('.mat-check:checked').forEach(chk => {
    const mid = Number(chk.value);
    const cant = Number(document.querySelector(`.mat-cant[data-mat="${mid}"]`).value) || 0;
    materiales.push({ idmaterial: mid, cantidadNecesaria: cant });
  });

  const personal = [];
  document.querySelectorAll('.per-check:checked').forEach(chk => {
    personal.push(Number(chk.value));
  });

  const id = inputId.value;
  const datos = {
    nombreTratamiento: inputNombre.value.trim(),
    descripcion: inputDesc.value.trim() || null,
    duracionMinutos: Number(inputDur.value),
    frecuenciaMensual: Number(inputFrec.value),
    categoria_codCategoria: Number(inputCat.value),
    materiales: materiales,
    personal: personal
  };

  btnGuardar.disabled = true;
  try {
    if (id === '') {
      await window.api('/api/tratamientos', { method: 'POST', body: JSON.stringify(datos) });
      mostrarMensaje('Tratamiento creado correctamente.', 'success');
    } else {
      await window.api('/api/tratamientos/' + id, { method: 'PUT', body: JSON.stringify(datos) });
      mostrarMensaje('Tratamiento actualizado correctamente.', 'success');
    }
    modal.hide();
    cargar();
  } catch (error) {
    mostrarMensaje(window.textoError(error), 'danger');
    btnGuardar.disabled = false;
  }
});

async function eliminar(id) {
  const ok = await window.confirmar(
    '¿Eliminar este tratamiento?',
    { claseSi: 'btn-danger', botonSi: 'Sí, eliminar' }
  );
  if (!ok) return;
  try {
    await window.api('/api/tratamientos/' + id, { method: 'DELETE' });
    mostrarMensaje('Tratamiento eliminado correctamente.', 'success');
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