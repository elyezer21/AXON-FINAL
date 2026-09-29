// AXON · comportamiento mínimo del navegador. Archivo externo para poder cerrar la política de
// contenido (CSP) sin scripts en línea.
document.addEventListener('click', function (event) {
  var trigger = event.target.closest('[data-abrir-dialogo]');
  if (!trigger) return;
  var dialog = document.getElementById(trigger.getAttribute('data-abrir-dialogo'));
  if (dialog && typeof dialog.showModal === 'function') dialog.showModal();
});
