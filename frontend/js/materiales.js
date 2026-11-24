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

function cargar() {
  tabla.innerHTML = '';
  const items = window.datos.materiales;

  if (items.length === 0) {
    tabla.innerHTML = `<tr><td colspan="5" class="text-center text-muted py-3">No hay materiales registrados.</td></tr>`;
    return;
  }

  items.forEach(function (m) {
    const fila = document.createElement('tr');
    fila.innerHTML = `
      <td>${m.nombreMaterial}</td>
      <td>${m.unidad}</td>
      <td>${m.stock}</td>
      <td>$${m.precioUnidad.toFixed(2)}</td>
      <td class="text-end">
        <button class="btn btn-sm btn-outline-primary btn-editar" data-id="${m.idmaterial}">Editar</button>
        <button class="btn btn-sm btn-outline-danger btn-eliminar" data-id="${m.idmaterial}">Eliminar</button>
      </td>`;
    tabla.appendChild(fila);
  });

  document.querySelectorAll('.btn-editar').forEach(btn =>
    btn.addEventListener('click', () => abrirEditar(Number(btn.dataset.id))));
  document.querySelectorAll('.btn-eliminar').forEach(btn =>
    btn.addEventListener('click', () => eliminar(Number(btn.dataset.id))));
}

btnNuevo.addEventListener('click', function () {
  modalTitulo.textContent = 'Nuevo Material';
  form.reset();
  inputId.value = '';
  btnGuardar.disabled = true;
  limpiarValidaciones();
  modal.show();
});

function abrirEditar(id) {
  const item = window.datos.materiales.find(m => m.idmaterial === id);
  if (!item) return;
  modalTitulo.textContent = 'Editar Material';
  inputId.value = item.idmaterial;
  inputNombre.value = item.nombreMaterial;
  inputUnidad.value = item.unidad;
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
  const nombreOk = nombre.length >= 2;
  inputNombre.classList.toggle('is-invalid', !nombreOk && nombre.length > 0);
  if (!nombreOk) valido = false;

  const unidad = inputUnidad.value.trim();
  const unidadOk = unidad.length >= 1;
  inputUnidad.classList.toggle('is-invalid', !unidadOk && unidad.length > 0);
  if (!unidadOk) valido = false;

  const stock = inputStock.value.trim();
  const stockOk = stock !== '' && Number(stock) >= 0;
  inputStock.classList.toggle('is-invalid', !stockOk && stock.length > 0);
  if (!stockOk) valido = false;

  const precio = inputPrecio.value.trim();
  const precioOk = precio !== '' && Number(precio) >= 0;
  inputPrecio.classList.toggle('is-invalid', !precioOk && precio.length > 0);
  if (!precioOk) valido = false;

  btnGuardar.disabled = !valido;
  return valido;
}

function limpiarValidaciones() {
  [inputNombre, inputUnidad, inputStock, inputPrecio].forEach(i =>
    i.classList.remove('is-invalid'));
}

btnGuardar.addEventListener('click', function (e) {
  e.preventDefault();
  if (!validar()) return;

  const id = inputId.value;
  const datos = {
    nombreMaterial: inputNombre.value.trim(),
    unidad: inputUnidad.value.trim(),
    stock: Number(inputStock.value),
    precioUnidad: Number(inputPrecio.value)
  };

  if (id === '') {
    datos.idmaterial = window.datos.siguienteIdMaterial++;
    window.datos.materiales.push(datos);
    mostrarMensaje('Material creado correctamente.', 'success');
  } else {
    const i = window.datos.materiales.findIndex(m => m.idmaterial === Number(id));
    if (i !== -1) {
      datos.idmaterial = Number(id);
      window.datos.materiales[i] = datos;
      mostrarMensaje('Material actualizado correctamente.', 'success');
    }
  }

  modal.hide();
  cargar();
});

function eliminar(id) {
  const item = window.datos.materiales.find(m => m.idmaterial === id);
  if (!item) return;
  if (!confirm(`¿Eliminar el material ${item.nombreMaterial}?`)) return;
  window.datos.materiales = window.datos.materiales.filter(m => m.idmaterial !== id);
  mostrarMensaje('Material eliminado correctamente.', 'success');
  cargar();
}

function mostrarMensaje(texto, tipo) {
  divMensaje.textContent = texto;
  divMensaje.className = 'alert alert-' + tipo;
  divMensaje.classList.remove('d-none');
  setTimeout(() => divMensaje.classList.add('d-none'), 3000);
}

cargar();