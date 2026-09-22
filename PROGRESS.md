# Progreso

El agente actualiza este archivo al cerrar cada hito. Es lo primero que se lee en una sesión nueva,
después de `CLAUDE.md`. Manténlo corto: si crece más de dos páginas, resume los hitos viejos en una
línea cada uno.

---

## Estado

**Hito actual:** H0, sin empezar. Antes se hizo un prototipo navegable (ver abajo).

| Hito | Estado | Commit |
|---|---|---|
| Prototipo navegable (fuera del plan) | hecho | ver `git log` |
| H0 Esqueleto | pendiente: falta Maven y PostgreSQL en la máquina | |
| H1 Identidad | pendiente | |
| H2 Cartilla | pendiente | |
| H3 Permisos | pendiente | |
| H4 Canje y consulta | pendiente | |
| H5 Bitácora | pendiente | |
| H6 Pruebas y pipeline | pendiente | |
| H7 Agregar un registro | pendiente | |
| H8 Corregir y eliminar | pendiente | |
| H9 Emergencia | pendiente | |
| H10 Seguridad y PWA | pendiente | |

---

## Dónde quedó todo

`prototipo/index.html` es un solo archivo HTML + JS, sin build, que funciona en PC y en celular.
Cubre HU-01, 02, 04, 07, 08, 09 y 10 con los textos de `docs/UI.md` y los datos de ESPEC §8.
Toda lectura pasa por un objeto `srv` que valida sesión, rol, titularidad y permiso antes de
devolver datos, igual que lo hará Spring; cada método lleva el nombre de su ruta de ESPEC §3.
Trae una guía de demostración con credenciales, pruebas de acceso (403/404/302), reloj simulado y
la última respuesta del «servidor». Verificado en el navegador: el recorrido de aceptación de la
fase 1 completo. Sigue H0, cuando haya Maven y Postgres.

---

## Decisiones tomadas durante la implementación

- Se hizo un prototipo en HTML plano antes de H0, a pedido del equipo, porque la máquina no tiene
  Maven ni PostgreSQL. No sustituye la app Thymeleaf. Se descarta al llegar a H4.
- Textos que `docs/UI.md` no define y que se redactaron: errores de login («La cédula o la clave
  no coinciden. Revisa los dos datos.»), formato de cédula e idoneidad, código vacío o incompleto,
  código ya canjeado por otro profesional, sesión expirada, pantallas 403/404, estado vacío de la
  cartilla. Hay que revisarlos con el equipo.
- En Actividad, `CONSULTA_DENEGADA` usa la marca ■ en `--alerta`; UI.md solo define ○ ■ ◆.
- Etiqueta de procedencia «con documento»: fondo papel oscuro con borde sólido, como en la
  captura 02, no fondo `--tinta` como dice UI.md §1. **Contradice UI.md**; decidir cuál gana.
- Intentar un código vencido, revocado o de otro profesional se anota en la bitácora de la
  paciente como `CONSULTA_DENEGADA`.

---

## Decisiones pendientes

Las cuatro de la sección 9 de `docs/ESPEC.md`, más:

5. Clave del Dr. Solís: ESPEC §8 no la da; el prototipo usa `axon1234`.
6. Los códigos de ejemplo del diseño (`R4T-88B`) usan el `8`, que el alfabeto excluye.

---

## Deuda técnica

- Prototipo: claves en claro, sesión en `sessionStorage`, datos en `localStorage`, filtrado en el
  navegador. Todo eso es solo de demostración; RS-04 y RS-11 exigen hacerlo en el servidor.
- Handoff de Claude Design (`AXON v2.dc.html`) sin importar: el conector no estaba disponible en
  la sesión.
