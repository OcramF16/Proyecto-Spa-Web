// Modal de confirmación reutilizable. Devuelve una Promise<boolean>.
window.confirmar = function (mensaje, opciones = {}) {
    return new Promise(function (resolve) {
        const titulo = opciones.titulo || 'Confirmar';
        const botonSi = opciones.botonSi || 'Sí, continuar';
        const botonNo = opciones.botonNo || 'Cancelar';
        const claseSi = opciones.claseSi || 'btn-primary';

        const html = `
          <div class="modal fade" tabindex="-1">
            <div class="modal-dialog modal-dialog-centered">
              <div class="modal-content">
                <div class="modal-header">
                  <h5 class="modal-title">${window.esc(titulo)}</h5>
                  <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                </div>
                <div class="modal-body"><p class="mb-0">${window.esc(mensaje)}</p></div>
                <div class="modal-footer">
                  <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">${window.esc(botonNo)}</button>
                  <button type="button" class="btn ${claseSi}" id="confirm-modal-si">${window.esc(botonSi)}</button>
                </div>
              </div>
            </div>
          </div>`;

        const contenedor = document.createElement('div');
        contenedor.innerHTML = html;
        const modalEl = contenedor.firstElementChild;
        document.body.appendChild(modalEl);

        const modal = new bootstrap.Modal(modalEl, { backdrop: 'static' });
        let decidido = false;

        modalEl.querySelector('#confirm-modal-si').addEventListener('click', function () {
            decidido = true;
            modal.hide();
        });
        modalEl.addEventListener('hidden.bs.modal', function () {
            modalEl.remove();
            resolve(decidido);
        });

        modal.show();
    });
};