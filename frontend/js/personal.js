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
const btnGuardar  = document.getElementById('btn-guardar');
const divMensaje  = document.getElementById('mensaje');
const modal       = new bootstrap.Modal(modalEl);

let areasCache = [];
let distritosCache = [];

async function cargar() {
  tabla.innerHTML = '';
  try {
    const resultados = await Promise.all([
      window.api('/api/personal'),
      window.api('/api/areas'),
      window.api('/api/distritos')
    ]);
    const items = resultados[0];
    areasCache = resultados[1];
    distritosCache = resultados[2];

    if (items.length === 0) {
      tabla.innerHTML = `<tr><td colspan="6" class="text-center text-muted py-3">No hay empleados.</td></tr>`;
      return;
    }
    items.forEach(function (p) {
      const fila = document.createElement('tr');
      fila.innerHTML = `
        <td>${window.esc(p.nombreEmpleado)}</td>
        <td>${window.esc(p.especialidad)}</td>
        <td>${window.esc(p.nombreArea)}</td>
        <td>${window.esc(p.nombreDistrito)}</td>
        <td>${window.esc(p.tipoEmpleado)}</td>
        <td class="text-end">
          <button class="btn btn-sm btn-outline-primary btn-editar" data-id="${p.idEmpleado}">Editar</button>
          <button class="btn btn-sm btn-outline-danger btn-eliminar" data-id="${p.idEmpleado}">Eliminar</button>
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

function llenarCombos() {
  inputArea.innerHTML = '';
  areasCache.forEach(a => {
    const op = document.createElement('option');
    op.value = a.idarea;
    op.textContent = a.nombreArea;
    inputArea.appendChild(op);
  });
  inputDist.innerHTML = '';
  distritosCache.forEach(d => {
    const op = document.createElement('option');
    op.value = d.codDistrito;
    op.textContent = d.nombreDistrito;
    inputDist.appendChild(op);
  });
}

btnNuevo.addEventListener('click', function () {
  modalTitulo.textContent = 'Nuevo Empleado';
  form.reset();
  inputId.value = '';
  llenarCombos();
  btnGuardar.disabled = true;
  limpiarValidaciones();
  modal.show();
});

function abrirEditar(id, items) {
  const item = items.find(p => p.idEmpleado === id);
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
  btnGuardar.disabled = false;
  limpiarValidaciones();
  modal.show();
}

[inputNombre, inputEsp, inputHoras, inputDni].forEach(i =>
  i.addEventListener('input', validar));

function validar() {
  let valido = true;
  const marcar = (input, ok) => input.classList.toggle('is-invalid', !ok && input.value.trim().length > 0);

  const nombreOk = inputNombre.value.trim().length >= 2;
  const espOk = inputEsp.value.trim().length >= 2;
  const horasOk = /^\d+$/.test(inputHoras.value.trim()) && Number(inputHoras.value) >= 1 && Number(inputHoras.value) <= 60;
  const dniOk = /^\d{11}$/.test(inputDni.value.trim());

  marcar(inputNombre, nombreOk);
  marcar(inputEsp, espOk);
  marcar(inputHoras, horasOk);
  marcar(inputDni, dniOk);

  valido = nombreOk && espOk && horasOk && dniOk;
  btnGuardar.disabled = !valido;
  return valido;
}

function limpiarValidaciones() {
  [inputNombre, inputEsp, inputHoras, inputDni].forEach(i =>
    i.classList.remove('is-invalid'));
}

btnGuardar.addEventListener('click', async function (e) {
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
    tipoEmpleado: inputTipo.value
  };

  btnGuardar.disabled = true;
  try {
    if (id === '') {
      await window.api('/api/personal', { method: 'POST', body: JSON.stringify(datos) });
      mostrarMensaje('Empleado creado correctamente.', 'success');
    } else {
      await window.api('/api/personal/' + id, { method: 'PUT', body: JSON.stringify(datos) });
      mostrarMensaje('Empleado actualizado correctamente.', 'success');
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
    '¿Eliminar este empleado?',
    { claseSi: 'btn-danger', botonSi: 'Sí, eliminar' }
  );
  if (!ok) return;
  try {
    await window.api('/api/personal/' + id, { method: 'DELETE' });
    mostrarMensaje('Empleado eliminado correctamente.', 'success');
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