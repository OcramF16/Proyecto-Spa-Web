//Datos simulados, luego los cambiamos para integrar el backend con Sqlite

window.datos = {

  clientes: [
    { idcliente: 1, nombreCliente: 'María López',  dni: '44444444444', telefono: '76458912', email: 'maria@example.com' },
    { idcliente: 2, nombreCliente: 'Juan García',  dni: '55555555555', telefono: '76321654', email: 'juan@example.com' },
    { idcliente: 3, nombreCliente: 'Elena Torres', dni: '66666666666', telefono: '76123498', email: 'elena@example.com' },
    { idcliente: 4, nombreCliente: 'Ricardo Díaz', dni: '77777777777', telefono: '76598732', email: 'ricardo@example.com' }
  ],
  siguienteIdCliente: 5,

  areas: [
    { idarea: 1, nombreArea: 'Masajes',            cantPersonalFijo: 4 },
    { idarea: 2, nombreArea: 'Faciales',           cantPersonalFijo: 3 },
    { idarea: 3, nombreArea: 'Manicura y Pedicura', cantPersonalFijo: 3 }
  ],
  siguienteIdArea: 4,

  categorias: [
    { codCategoria: 1, nombreCategoria: 'Masajes' },
    { codCategoria: 2, nombreCategoria: 'Faciales' },
    { codCategoria: 3, nombreCategoria: 'Hidroterapia' }
  ],
  siguienteIdCategoria: 4,

  distritos: [
    { codDistrito: 1, nombreDistrito: 'Centro' },
    { codDistrito: 2, nombreDistrito: 'Norte' },
    { codDistrito: 3, nombreDistrito: 'Sur' }
  ],
  siguienteIdDistrito: 4,

  materiales: [
    { idmaterial: 1, nombreMaterial: 'Aceite Esencial',  unidad: 'ml',       stock: 1000, precioUnidad: 2.5 },
    { idmaterial: 2, nombreMaterial: 'Crema Hidratante', unidad: 'ml',       stock: 500,  precioUnidad: 1.8 },
    { idmaterial: 3, nombreMaterial: 'Vendas',           unidad: 'unidad',   stock: 200,  precioUnidad: 0.5 }
  ],
  siguienteIdMaterial: 4,

    personal: [
    { idEmpleado: 1, nombreEmpleado: 'Ana Pérez',      especialidad: 'Masajista',   horasSemanales: 40, dni: '11111111111', telefono: '76984534', direccion: 'Calle 1', area_idarea: 1, distrito_codDistrito: 1, tipoEmpleado: 'fijo',     tarifaHora: 15 },
    { idEmpleado: 2, nombreEmpleado: 'Carlos Gómez',   especialidad: 'Esteticista', horasSemanales: 35, dni: '22222222222', telefono: '76123456', direccion: 'Calle 2', area_idarea: 2, distrito_codDistrito: 2, tipoEmpleado: 'fijo',     tarifaHora: 18 },
    { idEmpleado: 3, nombreEmpleado: 'Luisa Martínez', especialidad: 'Manicurista', horasSemanales: 30, dni: '33333333333', telefono: '76543210', direccion: 'Calle 3', area_idarea: 3, distrito_codDistrito: 3, tipoEmpleado: 'fijo',     tarifaHora: 12 },
    { idEmpleado: 4, nombreEmpleado: 'Pedro Sánchez',  especialidad: 'Masajista',   horasSemanales: 20, dni: '44444444444', telefono: '76459812', direccion: 'Calle 4', area_idarea: 1, distrito_codDistrito: 1, tipoEmpleado: 'suplente', tarifaHora: 14 }
  ],
  siguienteIdPersonal: 5,

  tratamientos: [
    { idtratamiento: 1, nombreTratamiento: 'Masaje Relajante', descripcion: 'Masaje con aceites', duracionMinutos: 60, frecuenciaMensual: 2, categoria_codCategoria: 1, materiales: [{idmaterial:1,cantidad:50},{idmaterial:3,cantidad:2}], personal: [1,4] },
    { idtratamiento: 2, nombreTratamiento: 'Limpieza Facial', descripcion: 'Limpieza profunda', duracionMinutos: 45, frecuenciaMensual: 1, categoria_codCategoria: 2, materiales: [{idmaterial:2,cantidad:20}], personal: [2] }
  ],
  siguienteIdTratamiento: 3,

  paquetes: [
    { idpaquete: 1, nombrePaquete: 'Spa Relax', descripcion: 'Masaje + Facial', tratamientos: [1,2] }
  ],
  siguienteIdPaquete: 2,

  citas: [
    { idSolicitud: 1, cliente_idcliente: 1, tratamiento_idtratamiento: 1, fecha: '2026-11-20', horaCita: '10:00', estado: 'planificada', precioRegistrado: 130, observaciones: '', idventa_paquete: null }
  ],
  siguienteIdCita: 2,

  ventas: [
    { idventa_paquete: 1, cliente_idcliente: 2, paquete_idpaquete: 1, fechaCompra: '2026-11-01', fechaInicio: '2026-11-10', fechaFin: '2026-12-10', precioVenta: 180 }
  ],
  siguienteIdVenta: 2
};
