// Reportes desde la BD (≥2 tablas) con exportación PDF y notificación por correo.
const selectReporte = document.getElementById('reporte');
const resultado = document.getElementById('resultado');
const btnEjecutar = document.getElementById('btn-ejecutar');
const btnPdf = document.getElementById('btn-pdf');
const btnCorreo = document.getElementById('btn-correo');
const inputCorreo = document.getElementById('correo-destino');
const mensajeReporte = document.getElementById('mensaje-reporte');

let definiciones = {};

const NOMBRES_COLUMNAS = {
    idtratamiento: 'Código',
    nombreTratamiento: 'Tratamiento',
    total_citas: 'Citas realizadas',
    codTratamiento: 'Código',
    material: 'Material',
    planificados: 'Planificados',
    utilizados: 'Utilizados',
    diferencia: 'Diferencia',
    distrito: 'Distrito',
    empleado: 'Empleado',
    dni: 'DNI',
    telefono: 'Teléfono',
    direccion: 'Dirección',
    tipoEmpleado: 'Tipo',
    idSolicitud: 'Cita #',
    fecha: 'Fecha',
    horaCita: 'Hora',
    precioRegistrado: 'Precio',
    idventa_paquete: 'Venta #',
    fechaCompra: 'Compra',
    fechaInicio: 'Inicio',
    fechaFin: 'Fin',
    nombrePaquete: 'Paquete',
    precioVenta: 'Precio venta',
    idEmpleado: 'Empleado #',
    nombreEmpleado: 'Nombre',
    especialidad: 'Especialidad',
};

function nombreColumna(col) {
    if (NOMBRES_COLUMNAS[col]) return NOMBRES_COLUMNAS[col];
    if (col.indexOf('_') !== -1) {
        const s = col.replace(/_/g, ' ');
        return s.charAt(0).toUpperCase() + s.slice(1);
    }
    return col;
}

function esColumnaMoneda(col) {
    return /precio|ingreso/i.test(col);
}

function formatearValor(col, valor) {
    if (valor === null || valor === undefined || valor === '') return '-';
    if (esColumnaMoneda(col) && !isNaN(Number(valor))) {
        return '$' + Number(valor).toLocaleString('es-ES', {
            minimumFractionDigits: 2, maximumFractionDigits: 2
        });
    }
    return valor;
}

function claveActual() {
    return selectReporte.value;
}

function actualizarFiltros() {
    const params = (definiciones[claveActual()] || {}).params || [];
    document.querySelectorAll('[data-param]').forEach(function (contenedor) {
        contenedor.classList.toggle('d-none', !params.includes(contenedor.dataset.param));
    });
}

function construirParametros() {
    const parametros = {};
    const necesarios = (definiciones[claveActual()] || {}).params || [];
    necesarios.forEach(function (nombre) {
        const campo = document.querySelector(`[data-param="${nombre}"] input`);
        if (campo && campo.value.trim()) parametros[nombre] = campo.value.trim();
    });
    return parametros;
}

function construirQuery() {
    const params = new URLSearchParams();
    Object.entries(construirParametros()).forEach(function (entrada) {
        params.set(entrada[0], entrada[1]);
    });
    return params.toString();
}

async function ejecutar() {
    const query = construirQuery();
    try {
        const datos = await window.api(`/api/reportes/${claveActual()}?${query}`);
        pintar(datos);
    } catch (error) {
        resultado.innerHTML = `<div class="alert alert-danger">${window.esc(error.message)}</div>`;
    }
}

function tabla(columnas, filas) {
    let html = '<div class="table-responsive"><table class="table table-sm table-striped table-bordered mb-0"><thead class="table-dark"><tr>';
    columnas.forEach(function (columna) {
        html += `<th>${window.esc(nombreColumna(columna))}</th>`;
    });
    html += '</tr></thead><tbody>';
    filas.forEach(function (fila, idxFila) {
        html += '<tr>';
        fila.forEach(function (valor, idxCol) {
            const col = columnas[idxCol];
            const mostrado = formatearValor(col, valor);
            html += `<td>${window.esc(mostrado)}</td>`;
        });
        html += '</tr>';
    });
    return html + '</tbody></table></div>';
}

function pintar(datos) {
    if (Array.isArray(datos)) {
        if (datos.length === 0) {
            resultado.innerHTML = `<p class="text-muted">${t('sinDatos')}</p>`;
            return;
        }
        const columnas = Object.keys(datos[0]).filter(function (clave) {
            return typeof datos[0][clave] !== 'object';
        });
        const filas = datos.map(function (fila) {
            return columnas.map(function (columna) {
                return fila[columna];
            });
        });
        resultado.innerHTML = tabla(columnas, filas);
        return;
    }

    const entradas = Object.entries(datos || {});
    if (entradas.length === 0) {
        resultado.innerHTML = `<p class="text-muted">${t('sinDatos')}</p>`;
        return;
    }
    resultado.innerHTML = tabla(
        ['Indicador', 'Valor'],
        entradas.map(function (entrada) {
            const clave = entrada[0];
            const valor = Array.isArray(entrada[1])
                ? `${entrada[1].length} registros`
                : (entrada[1] && typeof entrada[1] === 'object' ? JSON.stringify(entrada[1]) : entrada[1]);
            return [nombreColumna(clave), formatearValor(clave, valor)];
        })
    );
}

function aviso(texto, tipo) {
    mensajeReporte.textContent = texto;
    mensajeReporte.className = 'alert alert-' + tipo;
    mensajeReporte.classList.remove('d-none');
    setTimeout(function () { mensajeReporte.classList.add('d-none'); }, 4000);
}

btnEjecutar.addEventListener('click', ejecutar);
selectReporte.addEventListener('change', function () { actualizarFiltros(); ejecutar(); });

btnPdf.addEventListener('click', function () {
    window.location.href = `/api/reportes/${claveActual()}/pdf?${construirQuery()}`;
});

btnCorreo.addEventListener('click', async function () {
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(inputCorreo.value.trim())) {
        aviso('Escriba un correo válido.', 'danger');
        return;
    }
    try {
        const nombreReporte = (definiciones[claveActual()] || {}).nombre || claveActual();
        const datos = await window.api('/api/notificaciones/correo', {
            method: 'POST',
            body: JSON.stringify({
                destinatario: inputCorreo.value.trim(),
                asunto: `Reporte Clínica SPA - ${nombreReporte}`,
                mensaje: `Adjuntamos el reporte "${nombreReporte}" generado desde la web.`,
                reporte: claveActual(),
                parametros: construirParametros()
            })
        });
        aviso(datos.simulado
            ? 'Correo simulado con PDF adjunto (sin SMTP configurado).'
            : 'Correo enviado con el PDF adjunto.', 'success');
    } catch (error) {
        aviso(window.textoError ? window.textoError(error) : error.message, 'danger');
    }
});

async function inicializar() {
    try {
        definiciones = await window.api('/api/reportes');
        Object.entries(definiciones).forEach(function (entrada) {
            const opcion = document.createElement('option');
            opcion.value = entrada[0];
            opcion.textContent = entrada[1].nombre;
            selectReporte.appendChild(opcion);
        });
        selectReporte.value = 'top';
        actualizarFiltros();
        await ejecutar();
    } catch (error) {
        aviso(error.message, 'danger');
    }
}

inicializar();