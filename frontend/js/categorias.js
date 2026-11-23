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

function cargar() {
  tabla.innerHTML = '';
  const items = window.datos.categorias;

  if (items.length === 0) {
    tabla.innerHTML = `<tr><td colspan="2" class="text-center text-muted py-3">No hay categorías registradas.</td></tr>`;
    return;
  }

  items.forEach(function (c) {
    const fila = document.createElement('tr');
    fila.innerHTML = `
      <td>${c.nombreCategoria}</td>
      <td class="text-end">
        <button class="btn btn-sm btn-outline-primary btn-editar" data-id="${c.codCategoria}">Editar</button>
        <button class="btn btn-sm btn-outline-danger btn-eliminar" data-id="${c.codCategoria}">Eliminar</button>
      </td>`;
    tabla.appendChild(fila);
  });

  document.querySelectorAll('.btn-editar').forEach(btn =>
    btn.addEventListener('click', () => abrirEditar(Number(btn.dataset.id))));
  document.querySelectorAll('.btn-eliminar').forEach(btn =>
    btn.addEventListener('click', () => eliminar(Number(btn.dataset.id))));
}

btnNuevo.addEventListener('click', function () {
  modalTitulo.textContent = 'Nueva Categoría';
  form.reset();
  inputId.value = '';
  btnGuardar.disabled = true;
  inputNombre.classList.remove('is-invalid');
  modal.show();
});

function abrirEditar(id) {
  const item = window.datos.categorias.find(c => c.codCategoria === id);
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

btnGuardar.addEventListener('click', function (e) {
  e.preventDefault();
  const nombre = inputNombre.value.trim();
  if (nombre.length < 2) return;

  const id = inputId.value;
  const datos = { nombreCategoria: nombre };

  if (id === '') {
    datos.codCategoria = window.datos.siguienteIdCategoria++;
    window.datos.categorias.push(datos);
    mostrarMensaje('Categoría creada correctamente.', 'success');
  } else {
    const i = window.datos.categorias.findIndex(c => c.codCategoria === Number(id));
    if (i !== -1) {
      datos.codCategoria = Number(id);
      window.datos.categorias[i] = datos;
      mostrarMensaje('Categoría actualizada correctamente.', 'success');
    }
  }

  modal.hide();
  cargar();
});

function eliminar(id) {
  const item = window.datos.categorias.find(c => c.codCategoria === id);
  if (!item) return;
  if (!confirm(`¿Eliminar la categoría ${item.nombreCategoria}?`)) return;
  window.datos.categorias = window.datos.categorias.filter(c => c.codCategoria !== id);
  mostrarMensaje('Categoría eliminada correctamente.', 'success');
  cargar();
}

function mostrarMensaje(texto, tipo) {
  divMensaje.textContent = texto;
  divMensaje.className = 'alert alert-' + tipo;
  divMensaje.classList.remove('d-none');
  setTimeout(() => divMensaje.classList.add('d-none'), 3000);
}

cargar();