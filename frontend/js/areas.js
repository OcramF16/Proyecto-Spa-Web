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

async function cargar() {
  tabla.innerHTML = '';
  try {
    const items = await window.api('/api/areas');
    if (items.length === 0) {
      tabla.innerHTML = `<tr><td colspan="3" class="text-center text-muted py-3">No hay áreas registradas.</td></tr>`;
      return;
    }
    items.forEach(function (a) {
      const fila = document.createElement('tr');
      fila.innerHTML = `
        <td>${window.esc(a.nombreArea)}</td>
        <td>${a.cantPersonalFijo}</td>
        <td class="text-end">
          <button class="btn btn-sm btn-outline-primary btn-editar" data-id="${a.idarea}">Editar</button>
          <button class="btn btn-sm btn-outline-danger btn-eliminar" data-id="${a.idarea}">Eliminar</button>
        </td>`;
      tabla.appendChild(fila);
    });
    document.querySelectorAll('.btn-editar').forEach(btn =>
      btn.addEventListener('click', () => abrirEditar(Number(btn.dataset.id), items)));
    document.querySelectorAll('.btn-eliminar').forEach(btn =>
      btn.addEventListener('click', () => eliminar(Number(btn.dataset.id))));
  } catch (error) {
    mostrarMensaje(window.textoError(error), 'danger');
  }
}

btnNuevo.addEventListener('click', function () {
  modalTitulo.textContent = 'Nueva Área';
  form.reset();
  inputId.value = '';
  btnGuardar.disabled = true;
  limpiarValidaciones();
  modal.show();
});

function abrirEditar(id, items) {
  const item = items.find(a => a.idarea === id);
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
  const cantOk = /^\d+$/.test(cant) && Number(cant) >= 1 && Number(cant) <= 500;
  inputCant.classList.toggle('is-invalid', !cantOk && cant.length > 0);
  if (!cantOk) valido = false;

  btnGuardar.disabled = !valido;
  return valido;
}

function limpiarValidaciones() {
  [inputNombre, inputCant].forEach(i => i.classList.remove('is-invalid'));
}

btnGuardar.addEventListener('click', async function (e) {
  e.preventDefault();
  if (!validar()) return;

  const id = inputId.value;
  const datos = {
    nombreArea: inputNombre.value.trim(),
    cantPersonalFijo: Number(inputCant.value)
  };

  btnGuardar.disabled = true;
  try {
    if (id === '') {
      await window.api('/api/areas', { method: 'POST', body: JSON.stringify(datos) });
      mostrarMensaje('Área creada correctamente.', 'success');
    } else {
      await window.api('/api/areas/' + id, { method: 'PUT', body: JSON.stringify(datos) });
      mostrarMensaje('Área actualizada correctamente.', 'success');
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
    '¿Eliminar esta área?',
    { claseSi: 'btn-danger', botonSi: 'Sí, eliminar' }
  );
  if (!ok) return;
  try {
    await window.api('/api/areas/' + id, { method: 'DELETE' });
    mostrarMensaje('Área eliminada correctamente.', 'success');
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