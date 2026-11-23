const tabla       = document.getElementById('tabla');
const btnNuevo    = document.getElementById('btn-nuevo');
const modalEl     = document.getElementById('modal');
const modalTitulo = document.getElementById('modal-titulo');
const form        = document.getElementById('form');
const inputId     = document.getElementById('item-id');
const inputNombre = document.getElementById('p-nombre');
const inputEsp    = document.getElementById('p-especialidad');
const inputHoras  = document.getElementById('p-horas');
const inputDni    = document.getElementById('p-dni');
const inputTel    = document.getElementById('p-telefono');
const inputDir    = document.getElementById('p-direccion');
const inputArea   = document.getElementById('p-area');
const inputDist   = document.getElementById('p-distrito');
const inputTipo   = document.getElementById('p-tipo');
const inputTarifa = document.getElementById('p-tarifa');
const btnGuardar  = document.getElementById('btn-guardar');
const divMensaje  = document.getElementById('mensaje');
const modal       = new bootstrap.Modal(modalEl);

function llenarCombos() {
  inputArea.innerHTML = '';
  window.datos.areas.forEach(a => {
    const op = document.createElement('option');
    op.value = a.idarea;
    op.textContent = a.nombreArea;
    inputArea.appendChild(op);
  });
  inputDist.innerHTML = '';
  window.datos.distritos.forEach(d => {
    const op = document.createElement('option');
    op.value = d.codDistrito;
    op.textContent = d.nombreDistrito;
    inputDist.appendChild(op);
  });
}

function cargar() {
  tabla.innerHTML = '';
  const items = window.datos.personal;
  if (items.length === 0) {
    tabla.innerHTML = `<tr><td colspan="7" class="text-center text-muted py-3">No hay empleados.</td></tr>`;
    return;
  }
  items.forEach(function (p) {
    const area = window.datos.areas.find(a => a.idarea === p.area_idarea);
    const dist = window.datos.distritos.find(d => d.codDistrito === p.distrito_codDistrito);
    const fila = document.createElement('tr');
    fila.innerHTML = `
      <td>${p.nombreEmpleado}</td>
      <td>${p.especialidad}</td>
      <td>${area ? area.nombreArea : '-'}</td>
      <td>${dist ? dist.nombreDistrito : '-'}</td>
      <td>${p.tipoEmpleado}</td>
      <td>$${p.tarifaHora.toFixed(2)}</td>
      <td class="text-end">
        <button class="btn btn-sm btn-outline-primary btn-editar" data-id="${p.idEmpleado}">Editar</button>
        <button class="btn btn-sm btn-outline-danger btn-eliminar" data-id="${p.idEmpleado}">Eliminar</button>
      </td>`;
    tabla.appendChild(fila);
  });
  document.querySelectorAll('.btn-editar').forEach(btn =>
    btn.addEventListener('click', () => abrirEditar(Number(btn.dataset.id))));
  document.querySelectorAll('.btn-eliminar').forEach(btn =>
    btn.addEventListener('click', () => eliminar(Number(btn.dataset.id))));
}

btnNuevo.addEventListener('click', function () {
  modalTitulo.textContent = 'Nuevo Empleado';
  form.reset();
  inputId.value = '';
  llenarCombos();
  btnGuardar.disabled = true;
  modal.show();
});

function abrirEditar(id) {
  const item = window.datos.personal.find(p => p.idEmpleado === id);
  if (!item) return;
  modalTitulo.textContent = 'Editar Empleado';
  inputId.value = item.idEmpleado;
  inputNombre.value = item.nombreEmpleado;
  inputEsp.value = item.especialidad;
  inputHoras.value = item.horasSemanales;
  inputDni.value = item.dni;
  inputTel.value = item.telefono || '';
  inputDir.value = item.direccion || '';
  llenarCombos();
  inputArea.value = item.area_idarea;
  inputDist.value = item.distrito_codDistrito;
  inputTipo.value = item.tipoEmpleado;
  inputTarifa.value = item.tarifaHora;
  btnGuardar.disabled = false;
  modal.show();
}

[inputNombre, inputEsp, inputHoras, inputDni, inputTarifa].forEach(i =>
  i.addEventListener('input', validar));

function validar() {
  let valido = true;
  if (inputNombre.value.trim().length < 2) valido = false;
  if (inputEsp.value.trim().length < 2) valido = false;
  if (!/^\d+$/.test(inputHoras.value.trim()) || Number(inputHoras.value) < 1) valido = false;
  if (!/^\d{11}$/.test(inputDni.value.trim())) valido = false;
  if (inputTarifa.value.trim() === '' || Number(inputTarifa.value) < 0) valido = false;
  btnGuardar.disabled = !valido;
  return valido;
}

btnGuardar.addEventListener('click', function (e) {
  e.preventDefault();
  if (!validar()) return;
  const id = inputId.value;
  const datos = {
    nombreEmpleado: inputNombre.value.trim(),
    especialidad: inputEsp.value.trim(),
    horasSemanales: Number(inputHoras.value),
    dni: inputDni.value.trim(),
    telefono: inputTel.value.trim() || null,
    direccion: inputDir.value.trim() || null,
    area_idarea: Number(inputArea.value),
    distrito_codDistrito: Number(inputDist.value),
    tipoEmpleado: inputTipo.value,
    tarifaHora: Number(inputTarifa.value)
  };
  if (id === '') {
    datos.idEmpleado = window.datos.siguienteIdPersonal++;
    window.datos.personal.push(datos);
    mostrarMensaje('Empleado creado correctamente.', 'success');
  } else {
    const i = window.datos.personal.findIndex(p => p.idEmpleado === Number(id));
    if (i !== -1) {
      datos.idEmpleado = Number(id);
      window.datos.personal[i] = datos;
      mostrarMensaje('Empleado actualizado.', 'success');
    }
  }
  modal.hide(); cargar();
});

function eliminar(id) {
  const item = window.datos.personal.find(p => p.idEmpleado === id);
  if (!item) return;
  if (!confirm(`¿Eliminar a ${item.nombreEmpleado}?`)) return;
  window.datos.personal = window.datos.personal.filter(p => p.idEmpleado !== id);
  mostrarMensaje('Empleado eliminado.', 'success');
  cargar();
}

function mostrarMensaje(t, tipo) {
  divMensaje.textContent = t;
  divMensaje.className = 'alert alert-' + tipo;
  divMensaje.classList.remove('d-none');
  setTimeout(() => divMensaje.classList.add('d-none'), 3000);
}

cargar();