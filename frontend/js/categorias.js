const tabla       = document.getElementById('tabla');
const btnNuevo    = document.getElementById('btn-nuevo');
const modalEl     = document.getElementById('modal');
const modalTitulo = document.getElementById('modal-titulo');
const form        = document.getElementById('form');
const inputId     = document.getElementById('item-id');
const inputNombre = document.getElementById('item-nombre');
const btnGuardar  = document.getElementById('btn-guardar');
const divMensaje  = document.getElementById('mensaje');
const modal       = new bootstrap.Modal(modalEl);

async function cargar() {
  tabla.innerHTML = '';
  try {
    const items = await window.api('/api/categorias');
    if (items.length === 0) {
      tabla.innerHTML = `<tr><td colspan="2" class="text-center text-muted py-3">No hay categorías registradas.</td></tr>`;
      return;
    }
    items.forEach(function (c) {
      const fila = document.createElement('tr');
      fila.innerHTML = `
        <td>${window.esc(c.nombreCategoria)}</td>
        <td class="text-end">
          <button class="btn btn-sm btn-outline-primary btn-editar" data-id="${c.codCategoria}">Editar</button>
          <button class="btn btn-sm btn-outline-danger btn-eliminar" data-id="${c.codCategoria}">Eliminar</button>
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
  modalTitulo.textContent = 'Nueva Categoría';
  form.reset();
  inputId.value = '';
  btnGuardar.disabled = true;
  inputNombre.classList.remove('is-invalid');
  modal.show();
});

function abrirEditar(id, items) {
  const item = items.find(c => c.codCategoria === id);
  if (!item) return;
  modalTitulo.textContent = 'Editar Categoría';
  inputId.value = item.codCategoria;
  inputNombre.value = item.nombreCategoria;
  btnGuardar.disabled = false;
  inputNombre.classList.remove('is-invalid');
  modal.show();
}

inputNombre.addEventListener('input', function () {
  const nombre = inputNombre.value.trim();
  const ok = nombre.length >= 2;
  inputNombre.classList.toggle('is-invalid', !ok && nombre.length > 0);
  btnGuardar.disabled = !ok;
});

btnGuardar.addEventListener('click', async function (e) {
  e.preventDefault();
  const nombre = inputNombre.value.trim();
  if (nombre.length < 2) return;

  const id = inputId.value;
  const datos = { nombreCategoria: nombre };

  btnGuardar.disabled = true;
  try {
    if (id === '') {
      await window.api('/api/categorias', { method: 'POST', body: JSON.stringify(datos) });
      mostrarMensaje('Categoría creada correctamente.', 'success');
    } else {
      await window.api('/api/categorias/' + id, { method: 'PUT', body: JSON.stringify(datos) });
      mostrarMensaje('Categoría actualizada correctamente.', 'success');
    }
    modal.hide();
    cargar();
  } catch (error) {
    mostrarMensaje(window.textoError(error), 'danger');
    btnGuardar.disabled = false;
  }
});

async function eliminar(id) {
  if (!confirm('¿Eliminar esta categoría?')) return;
  try {
    await window.api('/api/categorias/' + id, { method: 'DELETE' });
    mostrarMensaje('Categoría eliminada correctamente.', 'success');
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
