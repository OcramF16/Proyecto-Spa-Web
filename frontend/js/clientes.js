//Referencias a elementos del HTML

const tablaClientes = document.getElementById('tabla-clientes');
const btnNuevo = document.getElementById('btn-nuevo-cliente');
const modalElemento = document.getElementById('modal-cliente');
const modalTitulo = document.getElementById('modal-titulo');
const formCliente = document.getElementById('form-cliente');
const inputId = document.getElementById('cliente-id');
const inputNombre = document.getElementById('cliente-nombre');
const inputDni = document.getElementById('cliente-dni');
const inputTelefono = document.getElementById('cliente-telefono');
const inputEmail = document.getElementById('cliente-email');
const btnGuardar = document.getElementById('btn-guardar-cliente');
const formError = document.getElementById('form-error');
const divMensaje = document.getElementById('mensaje');

//Instancia del modal de bootstrap para abrirlo o cerrarlo por JavaScript
const modal = new bootstrap.Modal(modalElemento);

//Para la tabla

function cargarClientes(){
    tablaClientes.innerHTML = '';  //Limpia la tabla

    const clientes = window.datos.clientes;

    if(clientes.length === 0){
        tablaClientes.innerHTML = `
        <tr>
            <td colspan="5" class="text-center text-muted py-3">
            No hay clientes registrados.
            </td>
        </tr>`;
        return;
    }

    clientes.forEach(function (c) {
        const fila = document.createElement('tr');

        //No mostrar el id de la base de datos del cliente
        fila.innerHTML = `
            <td>${c.nombreCliente}</td>
            <td>${c.dni}</td>
            <td>${c.telefono || '-'}</td>
            <td>${c.email}</td>
            <td class="text-end">
                <button class="btn btn-sm btn-outline-primary btn-editar" data-id="${c.idcliente}">
                    Editar
                </button>

                <button class="btn btn-sm btn-outline-danger btn-eliminar" data-id="${c.idcliente}">
                    Eliminar
                </button>
            </td>
        `;

        tablaClientes.appendChild(fila);
    });

    //Conectar los botones creados
    document.querySelectorAll('.btn-editar').forEach(function (btn){
        btn.addEventListener('click', function (){
            abrirEditar(Number(btn.dataset.id));   
        });
    });

    document.querySelectorAll('.btn-eliminar').forEach(function (btn){
        btn.addEventListener('click', function (){
            eliminarCliente(Number(btn.dataset.id)); 
        });
    });

}

btnNuevo.addEventListener('click', function(){
    modalTitulo.textContent = 'Nuevo Cliente';
    formCliente.reset();
    inputId.value = '';
    formError.classList.add('d-none');
    btnGuardar.disabled = true;
    limpiarValidaciones();
    modal.show();
});

function abrirEditar(id){
    const cliente = window.datos.clientes.find(function (c){
        return c.idcliente === id;
    });

    if(!cliente) return;
        
    modalTitulo.textContent = 'Editar Cliente';
    inputId.value  = cliente.idcliente;
    inputNombre.value  = cliente.nombreCliente;
    inputDni.value = cliente.dni;
    inputTelefono.value = cliente.telefono || '';
    inputEmail.value = cliente.email;
    
    formError.classList.add('d-none');
    btnGuardar.disabled = false;
    limpiarValidaciones();
    modal.show();
}

//Validaciones para datos de clientes
inputNombre.addEventListener('input', validarFormulario);
inputDni.addEventListener('input', validarFormulario);
inputTelefono.addEventListener('input', validarFormulario);
inputEmail.addEventListener('input', validarFormulario);

function validarFormulario(){
    let valido = true;

    //Validacion nombre
    const nombre = inputNombre.value.trim();
    const nombreOk = nombre.length >= 2 && /^[a-zA-ZaéíóúÁÉÍÓÚñÑ\s]+$/.test(nombre);
    inputNombre.classList.toggle('is-invalid', !nombreOk && nombre.length > 0);
    if(!nombreOk) valido = false;

    //Validacion dni
    const dni = inputDni.value.trim();
    const dniOk = /^\d{11}$/.test(dni);
    inputDni.classList.toggle('is-invalid', !dniOk && dni.length > 0);
    if(!dniOk) valido = false;

    //Validacion telefono
    const tel = inputTelefono.value.trim();
    const telOk = tel === '' || (/^\d{7,}$/.test(tel) && tel[0] !== '0');
    inputTelefono.classList.toggle('is-invalid', !telOk && tel.length > 0);
    
    //Validacion email
    const email = inputEmail.value.trim();
    const emailOk = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
    inputEmail.classList.toggle('is-invalid', !emailOk && email.length > 0);
    if(!emailOk) valido = false;

    //Para habilitar el boton si todo es valido
    btnGuardar.disabled = !valido;
    return valido;
}

function limpiarValidaciones(){
    [inputNombre, inputDni, inputTelefono, inputEmail].forEach(function(input){
        input.classList.remove('is-invalid');
    });
}

//GUARDAR

btnGuardar.addEventListener('click', function(evento){
    evento.preventDefault();

    if(!validarFormulario()) return;

    const id = inputId.value;
    const datos = {
        nombreCliente: inputNombre.value.trim(),
        dni: inputDni.value.trim(),                    
        telefono: inputTelefono.value.trim() || null,  
        email: inputEmail.value.trim()                 
    };

    if(id === ''){
        // Crear nuevo
        datos.idcliente = window.datos.siguienteIdCliente;
        window.datos.siguienteIdCliente++;
        window.datos.clientes.push(datos);
        mostrarMensaje('Cliente creado correctamente', 'success');
    }else{
        // Actualizar existente
        const indice = window.datos.clientes.findIndex(function (c){
            return c.idcliente === Number(id);
        });
        if(indice !== -1){
            datos.idcliente = Number(id);
            window.datos.clientes[indice] = datos;
            mostrarMensaje('Cliente actualizado correctamente.', 'success');
        }
    }

    modal.hide();
    cargarClientes();
});

//Eliminar

function eliminarCliente(id){
    const cliente = window.datos.clientes.find(function (c){
        return c.idcliente === id;
    });

    if(!cliente) return;

    const confirmado = confirm(`¿Eliminar a ${cliente.nombreCliente}?`);
    if(!confirmado) return;

    window.datos.clientes = window.datos.clientes.filter(function (c){
        return c.idcliente !== id;
    });

    mostrarMensaje('Cliente eliminado correctamente.', 'success');
    cargarClientes();
}

//Mensajes flotantes

function mostrarMensaje(texto, tipo){
    divMensaje.textContent = texto;
    divMensaje.className = 'alert alert-' + tipo;
    divMensaje.classList.remove('d-none');

    setTimeout(function (){
        divMensaje.classList.add('d-none');
    }, 3000);
}

cargarClientes();
