const tabla       = document.getElementById('tabla');
const btnNuevo    = document.getElementById('btn-nuevo');
const modalEl     = document.getElementById('modal');
const modalTitulo = document.getElementById('modal-titulo');
const form        = document.getElementById('form');
const inputId     = document.getElementById('item-id');
const inputNombre = document.getElementById('item-nombre');
const inputCant   = document.getElementById('item-cantidad');
const btnGuardar  = document.getElementById('btn-guardar');
const divMensaje  = document.getElementById('mensaje');
const modal       = new bootstrap.Modal(modalEl);

const MAX_PERSONAL_FIJO = 20;

function contarFijosEnArea(idArea) {
  return window.datos.personal.filter(
    p => p.area_idarea === idArea && p.tipoEmpleado === 'fijo'
  ).length;
}

function cargar() {
  tabla.innerHTML = '';
  const items = window.datos.areas;

  if (items.length === 0) {
    tabla.innerHTML = `<tr><td colspan="3" class="text-center text-muted py-3">No hay áreas registradas.</td></tr>`;
    return;
  }

  items.forEach(function (a) {
    const fijosActuales = contarFijosEnArea(a.idarea);
    const fila = document.createElement('tr');
    fila.innerHTML = `
      <td>${a.nombreArea}</td>
      <td>${a.cantPersonalFijo} <small class="text-muted">(asignados: ${fijosActuales})</small></td>
      <td class="text-end">
        <button class="btn btn-sm btn-outline-primary btn-editar" data-id="${a.idarea}">Editar</button>
        <button class="btn btn-sm btn-outline-danger btn-eliminar" data-id="${a.idarea}">Eliminar</button>
      </td>`;
    tabla.appendChild(fila);
  });

  document.querySelectorAll('.btn-editar').forEach(btn =>
    btn.addEventListener('click', () => abrirEditar(Number(btn.dataset.id))));
  document.querySelectorAll('.btn-eliminar').forEach(btn =>
    btn.addEventListener('click', () => eliminar(Number(btn.dataset.id))));
}

btnNuevo.addEventListener('click', function () {
  modalTitulo.textContent = 'Nueva Área';
  form.reset();
  inputId.value = '';
  btnGuardar.disabled = true;
  limpiarValidaciones();
  modal.show();
});

function abrirEditar(id) {
  const item = window.datos.areas.find(a => a.idarea === id);
  if (!item) return;
  modalTitulo.textContent = 'Editar Área';
  inputId.value = item.idarea;
  inputNombre.value = item.nombreArea;
  inputCant.value = item.cantPersonalFijo;
  btnGuardar.disabled = false;
  limpiarValidaciones();
  modal.show();
}

inputNombre.addEventListener('input', validar);
inputCant.addEventListener('input', validar);

function validar() {
  let valido = true;

  const nombre = inputNombre.value.trim();
  const nombreOk = nombre.length >= 2;
  inputNombre.classList.toggle('is-invalid', !nombreOk && nombre.length > 0);
  if (!nombreOk) valido = false;

  const cant = inputCant.value.trim();
  const cantNum = Number(cant);
  const cantOk = /^\d+$/.test(cant) && cantNum >= 1 && cantNum <= MAX_PERSONAL_FIJO;
  inputCant.classList.toggle('is-invalid', !cantOk && cant.length > 0);
  if (!cantOk) valido = false;

  btnGuardar.disabled = !valido;
  return valido;
}

function limpiarValidaciones() {
  [inputNombre, inputCant].forEach(i => i.classList.remove('is-invalid'));
}

btnGuardar.addEventListener('click', function (e) {
  e.preventDefault();
  if (!validar()) return;

  const id = inputId.value;
  const nuevaCant = Number(inputCant.value);

  // Si estamos editando, no permitir reducir por debajo de los fijos actuales
  if (id !== '') {
    const fijos = contarFijosEnArea(Number(id));
    if (nuevaCant < fijos) {
      alert(`No se puede reducir a ${nuevaCant} porque hay ${fijos} empleados fijos asignados a esta área. Reasigne primero.`);
      return;
    }
  }

  const datos = {
    nombreArea: inputNombre.value.trim(),
    cantPersonalFijo: nuevaCant
  };

  if (id === '') {
    datos.idarea = window.datos.siguienteIdArea++;
    window.datos.areas.push(datos);
    mostrarMensaje('Área creada correctamente.', 'success');
  } else {
    const i = window.datos.areas.findIndex(a => a.idarea === Number(id));
    if (i !== -1) {
      datos.idarea = Number(id);
      window.datos.areas[i] = datos;
      mostrarMensaje('Área actualizada correctamente.', 'success');
    }
  }

  modal.hide();
  cargar();
});

function eliminar(id) {
  const item = window.datos.areas.find(a => a.idarea === id);
  if (!item) return;

  const fijos = contarFijosEnArea(id);
  if (fijos > 0) {
    alert(`No se puede eliminar el área porque tiene ${fijos} empleado(s) fijo(s) asignado(s). Reasigne primero.`);
    return;
  }

  if (!confirm(`¿Eliminar el área ${item.nombreArea}?`)) return;
  window.datos.areas = window.datos.areas.filter(a => a.idarea !== id);
  mostrarMensaje('Área eliminada correctamente.', 'success');
  cargar();
}

function mostrarMensaje(texto, tipo) {
  divMensaje.textContent = texto;
  divMensaje.className = 'alert alert-' + tipo;
  divMensaje.classList.remove('d-none');
  setTimeout(() => divMensaje.classList.add('d-none'), 3000);
}

cargar();