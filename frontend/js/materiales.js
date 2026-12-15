const tabla       = document.getElementById('tabla');
const btnNuevo    = document.getElementById('btn-nuevo');
const modalEl     = document.getElementById('modal');
const modalTitulo = document.getElementById('modal-titulo');
const form        = document.getElementById('form');
const inputId     = document.getElementById('item-id');
const inputNombre = document.getElementById('item-nombre');
const inputUnidad = document.getElementById('item-unidad');
const inputStock  = document.getElementById('item-stock');
const inputPrecio = document.getElementById('item-precio');
const btnGuardar  = document.getElementById('btn-guardar');
const divMensaje  = document.getElementById('mensaje');
const modal       = new bootstrap.Modal(modalEl);

const UNIDADES_VALIDAS = ['ml','l','gota','g','kg','unidad','par','caja','frasco','sobre'];
const MAX_NUM = 1000000;

async function cargar() {
  tabla.innerHTML = '';
  try {
    const items = await window.api('/api/materiales');
    if (items.length === 0) {
      tabla.innerHTML = `<tr><td colspan="5" class="text-center text-muted py-3">No hay materiales registrados.</td></tr>`;
      return;
    }
    items.forEach(function (m) {
      const fila = document.createElement('tr');
      fila.innerHTML = `
        <td>${window.esc(m.nombreMaterial)}</td>
        <td>${window.esc(m.unidad)}</td>
        <td>${Number(m.stock).toFixed(2)}</td>
        <td>$${Number(m.precioUnidad).toFixed(2)}</td>
        <td class="text-end">
          <button class="btn btn-sm btn-outline-primary btn-editar" data-id="${m.idmaterial}">Editar</button>
          <button class="btn btn-sm btn-outline-danger btn-eliminar" data-id="${m.idmaterial}">Eliminar</button>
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
  modalTitulo.textContent = 'Nuevo Material';
  form.reset();
  inputId.value = '';
  btnGuardar.disabled = true;
  limpiarValidaciones();
  modal.show();
});

function abrirEditar(id, items) {
  const item = items.find(m => m.idmaterial === id);
  if (!item) return;
  modalTitulo.textContent = 'Editar Material';
  inputId.value = item.idmaterial;
  inputNombre.value = item.nombreMaterial;
  inputUnidad.value = item.unidad;
  if (!UNIDADES_VALIDAS.includes(item.unidad)) {
    // Si la unidad guardada no está en la lista, seleccionar el placeholder
    inputUnidad.value = '';
  }
  inputStock.value = item.stock;
  inputPrecio.value = item.precioUnidad;
  btnGuardar.disabled = false;
  limpiarValidaciones();
  modal.show();
}

[inputNombre, inputUnidad, inputStock, inputPrecio].forEach(i =>
  i.addEventListener('input', validar));

function validar() {
  let valido = true;

  const nombre = inputNombre.value.trim();
  const nombreOk = nombre.length >= 2 && nombre.length <= 120;
  inputNombre.classList.toggle('is-invalid', !nombreOk && nombre.length > 0);
  if (!nombreOk) valido = false;

  const unidadOk = UNIDADES_VALIDAS.includes(inputUnidad.value);
  inputUnidad.classList.toggle('is-invalid', !unidadOk && inputUnidad.value !== '');
  if (!unidadOk) valido = false;

  const stock = inputStock.value.trim();
  const stockOk = stock !== '' && Number(stock) >= 0 && Number(stock) <= MAX_NUM;
  inputStock.classList.toggle('is-invalid', !stockOk && stock.length > 0);
  if (!stockOk) valido = false;

  const precio = inputPrecio.value.trim();
  const precioOk = precio !== '' && Number(precio) >= 0 && Number(precio) <= MAX_NUM;
  inputPrecio.classList.toggle('is-invalid', !precioOk && precio.length > 0);
  if (!precioOk) valido = false;

  btnGuardar.disabled = !valido;
  return valido;
}

function limpiarValidaciones() {
  [inputNombre, inputUnidad, inputStock, inputPrecio].forEach(i =>
    i.classList.remove('is-invalid'));
}

btnGuardar.addEventListener('click', async function (e) {
  e.preventDefault();
  if (!validar()) return;

  const id = inputId.value;
  const datos = {
    nombreMaterial: inputNombre.value.trim(),
    unidad: inputUnidad.value,
    stock: Number(inputStock.value),
    precioUnidad: Number(inputPrecio.value)
  };

  btnGuardar.disabled = true;
  try {
    if (id === '') {
      await window.api('/api/materiales', { method: 'POST', body: JSON.stringify(datos) });
      mostrarMensaje('Material creado correctamente.', 'success');
    } else {
      await window.api('/api/materiales/' + id, { method: 'PUT', body: JSON.stringify(datos) });
      mostrarMensaje('Material actualizado correctamente.', 'success');
    }
    modal.hide();
    cargar();
  } catch (error) {
    mostrarMensaje(window.textoError(error), 'danger');
    btnGuardar.disabled = false;
  }
});

async function eliminar(id) {
  if (!(await window.confirmar('¿Eliminar este material?', { claseSi: 'btn-danger', botonSi: 'Sí, eliminar' }))) return;
  try {
    await window.api('/api/materiales/' + id, { method: 'DELETE' });
    mostrarMensaje('Material eliminado correctamente.', 'success');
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