// AXON · comportamiento mínimo del navegador. Archivo externo para poder cerrar la política de
// contenido (CSP) sin scripts en línea.
document.addEventListener('click', function (event) {
  var trigger = event.target.closest('[data-abrir-dialogo]');
  if (!trigger) return;
  var dialog = document.getElementById(trigger.getAttribute('data-abrir-dialogo'));
  if (dialog && typeof dialog.showModal === 'function') dialog.showModal();
});

// Visor del documento de un registro (HU-04, HU-11). Pide el archivo a /documento/{id}, que valida
// la sesión y la titularidad, y lo muestra desde memoria: el archivo no queda con dirección propia.
// Tres estados en data-estado: cargando, listo y error. Si falla, los datos del registro siguen ahí.
(function () {
  function mostrar(visor, estado) {
    visor.setAttribute('data-estado', estado);
    visor.querySelector('[data-visor-cargando]').hidden = estado !== 'cargando';
    visor.querySelector('[data-visor-documento]').hidden = estado !== 'listo';
    visor.querySelector('[data-visor-error]').hidden = estado !== 'error';
  }

  function cargar(visor) {
    var contenido = visor.querySelector('[data-visor-documento]');
    if (visor._url) URL.revokeObjectURL(visor._url);
    contenido.replaceChildren();
    mostrar(visor, 'cargando');

    fetch(visor.getAttribute('data-src'), { credentials: 'same-origin', cache: 'no-store' })
      .then(function (respuesta) {
        // Una sesión vencida redirige al login: eso tampoco es el documento.
        if (!respuesta.ok || respuesta.redirected) throw new Error('documento ' + respuesta.status);
        return respuesta.blob();
      })
      .then(function (archivo) {
        visor._url = URL.createObjectURL(archivo);
        var pdf = visor.getAttribute('data-tipo') === 'pdf';
        var el = document.createElement(pdf ? 'iframe' : 'img');
        el.setAttribute('data-testid', 'visor-archivo');
        if (pdf) {
          el.title = 'Documento del registro';
          mostrar(visor, 'listo');
        } else {
          el.alt = 'Documento del registro';
          el.onload = function () { mostrar(visor, 'listo'); };
          el.onerror = function () { mostrar(visor, 'error'); };
        }
        el.src = visor._url;
        contenido.appendChild(el);
      })
      .catch(function () { mostrar(visor, 'error'); });
  }

  document.addEventListener('click', function (event) {
    var boton = event.target.closest('[data-visor-reintentar]');
    if (boton) cargar(boton.closest('[data-visor]'));
  });

  document.querySelectorAll('[data-visor]').forEach(cargar);
})();
