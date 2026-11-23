const resultado = document.getElementById('resultado');

function tabla(titulo, columnas, filas) {
  let html = `<h4>${titulo}</h4><table class="table table-sm table-bordered table-striped">
    <thead class="table-dark"><tr>`;
  columnas.forEach(c => html += `<th>${c}</th>`);
  html += `</tr></thead><tbody>`;
  if (filas.length === 0) {
    html += `<tr><td colspan="${columnas.length}" class="text-center text-muted">Sin datos</td></tr>`;
  } else {
    filas.forEach(f => {
      html += '<tr>';
      f.forEach(c => html += `<td>${c}</td>`);
      html += '</tr>';
    });
  }
  html += `</tbody></table>`;
  resultado.innerHTML = html;
}

document.querySelectorAll('[data-rep]').forEach(btn => {
  btn.addEventListener('click', () => {
    const rep = btn.dataset.rep;

    if (rep === 'citas') {
      const filas = window.datos.citas.map(c => {
        const cli = window.datos.clientes.find(x => x.idcliente === c.cliente_idcliente);
        const t = window.datos.tratamientos.find(x => x.idtratamiento === c.tratamiento_idtratamiento);
        return [
          c.fecha, c.horaCita, cli ? cli.nombreCliente : '-',
          t ? t.nombreTratamiento : '-',
          '$' + Number(c.precioRegistrado).toFixed(2), c.estado
        ];
      });
      tabla('Citas Completas', ['Fecha', 'Hora', 'Cliente', 'Tratamiento', 'Precio', 'Estado'], filas);
    }

    else if (rep === 'ingresos') {
      const meses = {};
      window.datos.ventas.forEach(v => {
        const m = v.fechaCompra.slice(0, 7);
        if (!meses[m]) meses[m] = { paq: 0, indiv: 0 };
        meses[m].paq += Number(v.precioVenta);
      });
      window.datos.citas.forEach(c => {
        if (!c.idventa_paquete && c.estado === 'realizada') {
          const m = c.fecha.slice(0, 7);
          if (!meses[m]) meses[m] = { paq: 0, indiv: 0 };
          meses[m].indiv += Number(c.precioRegistrado);
        }
      });
      const filas = Object.keys(meses).map(m => [
        m, '$' + meses[m].paq.toFixed(2), '$' + meses[m].indiv.toFixed(2),
        '$' + (meses[m].paq + meses[m].indiv).toFixed(2)
      ]);
      tabla('Ingresos por Mes', ['Mes', 'Paquetes', 'Individuales', 'Total'], filas);
    }

    else if (rep === 'top') {
      const conteo = {};
      window.datos.citas.filter(c => c.estado === 'realizada').forEach(c => {
        const tid = c.tratamiento_idtratamiento;
        conteo[tid] = (conteo[tid] || 0) + 1;
      });
      const ordenado = Object.entries(conteo).sort((a, b) => b[1] - a[1]).slice(0, 3);
      const filas = ordenado.map(([tid, cnt]) => {
        const t = window.datos.tratamientos.find(x => x.idtratamiento === Number(tid));
        return [t ? t.nombreTratamiento : '-', cnt];
      });
      tabla('Top 3 Tratamientos Realizados', ['Tratamiento', 'Cantidad'], filas);
    }

    else if (rep === 'personal') {
      const filas = window.datos.personal.map(p => {
        const a = window.datos.areas.find(x => x.idarea === p.area_idarea);
        const d = window.datos.distritos.find(x => x.codDistrito === p.distrito_codDistrito);
        return [p.nombreEmpleado, p.especialidad, a ? a.nombreArea : '-',
                d ? d.nombreDistrito : '-', p.tipoEmpleado, '$' + p.tarifaHora.toFixed(2)];
      });
      tabla('Personal por Área', ['Nombre', 'Especialidad', 'Área', 'Distrito', 'Tipo', 'Tarifa/h'], filas);
    }

    else if (rep === 'paquetes') {
      const filas = window.datos.ventas.map(v => {
        const cli = window.datos.clientes.find(x => x.idcliente === v.cliente_idcliente);
        const pq = window.datos.paquetes.find(p => p.idpaquete === v.paquete_idpaquete);
        return [
          v.fechaCompra, cli ? cli.nombreCliente : '-',
          pq ? pq.nombrePaquete : '-', v.fechaInicio, v.fechaFin,
          '$' + Number(v.precioVenta).toFixed(2)
        ];
      });
      tabla('Paquetes Vendidos', ['Compra', 'Cliente', 'Paquete', 'Inicio', 'Fin', 'Precio'], filas);
    }
  });
});