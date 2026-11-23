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

function calcularPrecio(idTrat) {
  const t = window.datos.tratamientos.find(x => x.idtratamiento === idTrat);
  if (!t) return 0;
  let materiales = 0;
  t.materiales.forEach(m => {
    const mat = window.datos.materiales.find(x => x.idmaterial === m.idmaterial);
    if (mat) materiales += mat.precioUnidad * m.cantidad;
  });
  let manoObra = 0;
  if (t.personal.length > 0) {
    const tarifas = t.personal.map(pid => {
      const p = window.datos.personal.find(x => x.idEmpleado === pid);
      return p ? p.tarifaHora : 0;
    });
    const prom = tarifas.reduce((a, b) => a + b, 0) / tarifas.length;
    manoObra = (t.duracionMinutos / 60) * prom;
  }
  return materiales + manoObra;
}

function cargar() {
  tabla.innerHTML = '';
  const items = window.datos.tratamientos;
  if (items.length === 0) {
    tabla.innerHTML = `<tr><td colspan="7" class="text-center text-muted py-3">No hay tratamientos.</td></tr>`;
    return;
  }
  items.forEach(function (t) {
    const cat = window.datos.categorias.find(c => c.codCategoria === t.categoria_codCategoria);
    const precio = calcularPrecio(t.idtratamiento);
    const fila = document.createElement('tr');
    fila.innerHTML = `
      <td>${t.nombreTratamiento}</td>
      <td>${cat ? cat.nombreCategoria : '-'}</td>
      <td>${t.duracionMinutos} min</td>
      <td>${t.materiales.length}</td>
      <td>${t.personal.length}</td>
      <td>$${precio.toFixed(2)}</td>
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
}

function llenarFormulario(item) {
  inputCat.innerHTML = '';
  window.datos.categorias.forEach(c => {
    const op = document.createElement('option');
    op.value = c.codCategoria;
    op.textContent = c.nombreCategoria;
    inputCat.appendChild(op);
  });

  listaMat.innerHTML = '';
  window.datos.materiales.forEach(m => {
    const checked = item && item.materiales.some(x => x.idmaterial === m.idmaterial);
    const cant = checked ? item.materiales.find(x => x.idmaterial === m.idmaterial).cantidad : 1;
    const div = document.createElement('div');
    div.className = 'form-check mb-1';
    div.innerHTML = `
      <input class="form-check-input mat-check" type="checkbox" value="${m.idmaterial}" ${checked ? 'checked' : ''}>
      <label class="form-check-label">${m.nombreMaterial} ($${m.precioUnidad}/ ${m.unidad})</label>
      <input type="number" class="form-control form-control-sm d-inline-block mat-cant" 
             style="width:80px;" value="${cant}" min="0.01" step="0.01" data-mat="${m.idmaterial}">`;
    listaMat.appendChild(div);
  });

  listaPer.innerHTML = '';
  window.datos.personal.filter(p => p.tipoEmpleado === 'fijo').forEach(p => {
    const checked = item && item.personal.includes(p.idEmpleado);
    const div = document.createElement('div');
    div.className = 'form-check';
    div.innerHTML = `
      <input class="form-check-input per-check" type="checkbox" value="${p.idEmpleado}" ${checked ? 'checked' : ''}>
      <label class="form-check-label">${p.nombreEmpleado} ($${p.tarifaHora}/h)</label>`;
    listaPer.appendChild(div);
  });

  document.querySelectorAll('.mat-check, .mat-cant, .per-check').forEach(el =>
    el.addEventListener('change', actualizarPrecio));

  if (item) {
    inputCat.value = item.categoria_codCategoria;
  }
  actualizarPrecio();
}

function actualizarPrecio() {
  let matTotal = 0;
  document.querySelectorAll('.mat-check:checked').forEach(chk => {
    const mid = Number(chk.value);
    const cant = Number(document.querySelector(`.mat-cant[data-mat="${mid}"]`).value) || 0;
    const m = window.datos.materiales.find(x => x.idmaterial === mid);
    if (m) matTotal += m.precioUnidad * cant;
  });

  const dur = Number(inputDur.value) || 0;
  const tarifas = [];
  document.querySelectorAll('.per-check:checked').forEach(chk => {
    const p = window.datos.personal.find(x => x.idEmpleado === Number(chk.value));
    if (p) tarifas.push(p.tarifaHora);
  });
  const prom = tarifas.length > 0 ? tarifas.reduce((a,b)=>a+b,0)/tarifas.length : 0;
  const manoObra = (dur / 60) * prom;

  spanPrecio.textContent = '$' + (matTotal + manoObra).toFixed(2);
  validar();
}

btnNuevo.addEventListener('click', function () {
  modalTitulo.textContent = 'Nuevo Tratamiento';
  form.reset();
  inputId.value = '';
  inputFrec.value = 0;
  llenarFormulario(null);
  btnGuardar.disabled = true;
  modal.show();
});

function abrirEditar(id) {
  const item = window.datos.tratamientos.find(t => t.idtratamiento === id);
  if (!item) return;
  modalTitulo.textContent = 'Editar Tratamiento';
  inputId.value = item.idtratamiento;
  inputNombre.value = item.nombreTratamiento;
  inputDesc.value = item.descripcion || '';
  inputDur.value = item.duracionMinutos;
  inputFrec.value = item.frecuenciaMensual;
  llenarFormulario(item);
  btnGuardar.disabled = false;
  modal.show();
}

[inputNombre, inputDur, inputFrec].forEach(i => i.addEventListener('input', validar));

function validar() {
  let valido = true;
  if (inputNombre.value.trim().length < 2) valido = false;
  if (inputDur.value.trim() === '' || Number(inputDur.value) < 1) valido = false;
  if (inputFrec.value.trim() === '' || Number(inputFrec.value) < 0) valido = false;
  if (inputCat.value === '') valido = false;
  btnGuardar.disabled = !valido;
  return valido;
}

btnGuardar.addEventListener('click', function (e) {
  e.preventDefault();
  if (!validar()) return;

  const materiales = [];
  document.querySelectorAll('.mat-check:checked').forEach(chk => {
    const mid = Number(chk.value);
    const cant = Number(document.querySelector(`.mat-cant[data-mat="${mid}"]`).value) || 0;
    materiales.push({ idmaterial: mid, cantidad: cant });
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

  if (id === '') {
    datos.idtratamiento = window.datos.siguienteIdTratamiento++;
    window.datos.tratamientos.push(datos);
    mostrarMensaje('Tratamiento creado correctamente.', 'success');
  } else {
    const i = window.datos.tratamientos.findIndex(t => t.idtratamiento === Number(id));
    if (i !== -1) {
      datos.idtratamiento = Number(id);
      window.datos.tratamientos[i] = datos;
      mostrarMensaje('Tratamiento actualizado.', 'success');
    }
  }
  modal.hide(); cargar();
});

function eliminar(id) {
  const item = window.datos.tratamientos.find(t => t.idtratamiento === id);
  if (!item) return;
  if (!confirm(`¿Eliminar el tratamiento ${item.nombreTratamiento}?`)) return;
  window.datos.tratamientos = window.datos.tratamientos.filter(t => t.idtratamiento !== id);
  mostrarMensaje('Tratamiento eliminado.', 'success');
  cargar();
}

function mostrarMensaje(t, tipo) {
  divMensaje.textContent = t;
  divMensaje.className = 'alert alert-' + tipo;
  divMensaje.classList.remove('d-none');
  setTimeout(() => divMensaje.classList.add('d-none'), 3000);
}

cargar();