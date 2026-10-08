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

// Agregar un registro (HU-03, UI.md 07). La foto entra por el input de archivo con capture, que abre
// la cámara del sistema sin pedir HTTPS; nada de getUserMedia. «Otro archivo» no lleva capture, así
// el teléfono ofrece la galería, sus archivos o un PDF (DEC-27). Queda adjunto uno solo, y el botón
// dice si el registro se guardará con documento o sin él. Tipo y tope de 10 MB los vuelve a revisar
// el servidor por el contenido: aquí solo se avisa antes de mandar el archivo.
(function () {
  var form = document.querySelector('[data-agregar]');
  if (!form) return;
  var MAX_BYTES = 10 * 1024 * 1024;
  var TIPOS = ['image/jpeg', 'image/png', 'image/webp', 'application/pdf'];
  var foto = form.querySelector('#foto');
  var otro = form.querySelector('#archivo');
  var sinDocumento = form.querySelector('[data-sin-documento]');
  var conDocumento = form.querySelector('[data-con-documento]');
  var vista = form.querySelector('[data-adjunto-vista]');
  var hoja = form.querySelector('[data-adjunto-hoja]');
  var texto = form.querySelector('[data-adjunto-texto]');
  var avisoPeso = form.querySelector('[data-aviso-peso]');
  var avisoTipo = form.querySelector('[data-aviso-tipo]');
  var guardar = form.querySelector('[data-guardar]');
  var url = null;

  function mostrarHoja() {
    vista.hidden = true;
    hoja.hidden = false;
  }

  function actualizar() {
    var input = foto.files.length ? foto : (otro.files.length ? otro : null);
    var archivo = input ? input.files[0] : null;
    if (url) URL.revokeObjectURL(url);
    url = null;
    vista.removeAttribute('src');
    sinDocumento.hidden = !!archivo;
    conDocumento.hidden = !archivo;
    guardar.textContent = archivo ? 'Guardar con documento' : 'Guardar sin documento';
    if (!archivo) return;
    var imagen = archivo.type.indexOf('image/') === 0;
    texto.textContent = input === foto ? 'Foto tomada'
      : (imagen ? 'Imagen adjunta · ' : 'PDF adjunto · ') + archivo.name;
    if (imagen) {
      // Vista previa desde memoria; si el navegador no sabe dibujarla, queda la hoja.
      url = URL.createObjectURL(archivo);
      vista.onerror = mostrarHoja;
      vista.src = url;
      vista.hidden = false;
      hoja.hidden = true;
    } else {
      mostrarHoja();
    }
  }

  function alElegir(input, elOtro) {
    input.addEventListener('change', function () {
      avisoPeso.hidden = true;
      avisoTipo.hidden = true;
      var archivo = input.files[0];
      if (!archivo) {
        actualizar();
        return;
      }
      // Si el navegador no dice el tipo, decide el servidor.
      if (archivo.type && TIPOS.indexOf(archivo.type) < 0) {
        input.value = '';
        avisoTipo.hidden = false;
      } else if (archivo.size > MAX_BYTES) {
        input.value = '';
        avisoPeso.hidden = false;
      } else {
        elOtro.value = '';
      }
      actualizar();
    });
  }

  alElegir(foto, otro);
  alElegir(otro, foto);
  form.querySelector('[data-quitar-documento]').addEventListener('click', function () {
    foto.value = '';
    otro.value = '';
    actualizar();
    foto.focus();
  });
  // Al volver con el botón atrás, el navegador puede traer el archivo ya elegido.
  actualizar();
})();
