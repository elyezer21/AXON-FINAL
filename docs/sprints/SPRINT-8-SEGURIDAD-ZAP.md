# Sprint 8 · Análisis OWASP ZAP baseline (19-11-2026)

**Fuente:** archivo `zap-reporte.json` descargado del job `zap-baseline` de GitLab CI, ZAP 2.17.0, generación 2026-11-19T14:21:13Z. Objetivo examinado: `http://localhost:8080` dentro del runner de CI. **Se trata del análisis anterior a los cambios de este PR**, no de una nueva ejecución tras las correcciones.

## Resultados comprobados

| Severidad | Alertas distintas | Hallazgos y evidencia |
|---|---:|---|
| Alta | 0 | ZAP no informó alertas de riesgo alto. |
| Media | 2 | **10202**: falta de token CSRF en `<form method="dialog">` de `/pro` y `/pro?error` (2 instancias; confianza baja). **10055-6**: CSP con `style-src 'unsafe-inline'` (5 instancias; confianza alta). |
| Baja | 1 | **90004-2**: falta de cabecera Cross-Origin-Embedder-Policy (5 instancias; confianza media). |
| Informativa | 3 | Contenido no cacheable; cookie de sesión identificada; atributo HTML potencialmente controlable por usuario en formulario `/registro`. |

ZAP agregó una observación de nivel bajo en sus *insights* indicando un error en el log (`insight.log.error` = 1); conviene conservar y examinar `zap.log`. El escaneo baseline no es una prueba autenticada completa ni garantiza la ausencia de vulnerabilidades de negocio.

## Tratamiento en PR #5

1. **CSP (medio):** migración de atributos `style` de plantillas a CSS local y eliminación de `unsafe-inline` de `style-src` para ambas cadenas de Spring Security. Requiere prueba visual y nueva ejecución de ZAP; comprobar también estilos dinámicos manipulados desde JavaScript.
2. **CSRF en diálogo (medio, probable falso positivo):** el elemento reportado era exclusivamente `<form method="dialog">`, que cierra un aviso local y no realiza solicitudes HTTP. Se sustituyó por un botón de cierre manejado por `/js/axon.js`. Verificar que el diálogo se abre y cierra y que los formularios POST reales conservan defensa CSRF de Spring Security.
3. **COEP ausente (bajo):** no se activa `require-corp` automáticamente; probar compatibilidad con documentos y vistas `blob:` antes de imponerla. Documentar riesgo residual o agregar cabecera tras pruebas controladas.
4. **Informativas:** `no-store` es apropiado para contenido médico; identificación de JSESSIONID no implica defecto. El posible reflejo XSS se localizó en `/registro`; la plantilla usa `th:value`, que escapa valores, pero debe validarse con entradas especiales y revisión de la salida efectiva.

## Criterios de verificación del PR #5

- Ejecutar `mvn clean test` y `mvn verify -Pe2e` sobre el PR en entorno aislado, comparar pantallas móviles y formularios, verificar el cierre del diálogo profesional.
- El JavaScript de permisos ya no utiliza `bar.style.width`: las barras se sustituyeron por elementos `<progress>` y se actualiza su propiedad `value`. Verificar comportamiento en navegador y comparar el diseño con el original.
- Obtener un nuevo `zap-reporte.json` del commit posterior a este PR y comparar por identificador de alerta, riesgo y confianza.
- No dar por resueltos los dos hallazgos medios ni el bajo hasta verificación de la versión modificada. El job `zap-baseline` está configurado para fallar solo ante alertas altas.


## Validación automatizada posterior a las correcciones (19-11-2026)

La rama `sprint8-csp-sin-estilos-inline` se validó en GitHub Actions con PostgreSQL 17 aislado en un contenedor de CI. La regresión (ejecución [#44548171979](https://github.com/mariaafferrerv/AXON/actions/runs/44548171979)) confirmó **279 pruebas unitarias y web** y **35 Selenium E2E**: **314 pruebas, 0 fallos, 0 errores**, con `BUILD SUCCESS`. El incremento frente a las 277 anteriores corresponde a dos casos de seguridad nuevos.

Una nueva ejecución OWASP ZAP baseline sobre el código corregido (ejecución [#44548171837](https://github.com/mariaafferrerv/AXON/actions/runs/44548171837)) produjo:

| Riesgo | Antes (GitLab) | Después (GitHub Actions) |
|---|---:|---:|
| Alto | 0 | **0** |
| Medio | 2 | **0** |
| Bajo | 1 | **1** |
| Informativo | 3 | **3** |

En el log del nuevo job, los identificadores **10055** (CSP) y **10202** (CSRF diálogo) figuran como **PASS**. El único aviso de riesgo bajo restante es **90004** (cabecera COEP), pendiente de probar su compatibilidad con el visor. Se conservó el nuevo reporte JSON/HTML como artefacto del job `axon-sprint8-zap`.

**Alcance de esta evidencia:** escaneo ZAP de tipo baseline sobre páginas públicas en el runner local, no prueba de penetración completa ni auditoría autenticada de datos clínicos. No acredita inexistencia absoluta de vulnerabilidades. La revisión visual se documenta en el seguimiento local.

## Seguimiento local del Sprint 8 (19-11-2026)

La verificación partió de `c8c75523`, el merge del PR #5. El lanzador `python3 scripts/selenium-local.py`
prepara PostgreSQL 17 con datos sintéticos, un almacén temporal y una instancia de AXON con su propio
puerto en `127.0.0.1`. Los procesos se cierran al terminar. La carpeta temporal se elimina y los
logs e informes quedan en `target/`. En Windows el comando equivalente es `py -3 scripts/selenium-local.py`.

- **Regresión local.** Pasaron 279 pruebas unitarias y web y 35 de Selenium en Linux con Java 21,
  PostgreSQL 17.7 y Chromium 156. Se comprobó el cierre de los puertos y el borrado de la carpeta temporal.
  El perfil Maven de Selenium exige una URL explícita. La prueba de invocación sin URL se detuvo antes de abrir Chrome.
- **Revisión visual.** Se probaron ventanas de 375 y 1280 px en Chromium 156 y Firefox 153. Se verificaron el formulario de adjuntos,
  la vista previa JPG, el indicador de PDF adjunto, el diálogo de registro profesional y las barras de tiempo
  en el código, la lista de permisos y la consulta. El temporizador avanzó y el botón «Entendido» cerró el diálogo
  sin enviar un POST. Las pantallas revisadas se ajustaron al ancho de la ventana.
- **COEP (90004, bajo).** Se añadieron `require-corp` y `credentialless` en respuestas de prueba en
  localhost, con `COOP: same-origin`. En Chromium 156 y Firefox 153 se confirmó `crossOriginIsolated`,
  la apertura de PDF e imágenes `blob:` en paciente y profesional, y la vista previa JPG. Las capturas
  del PDF de la paciente coincidieron con las de la configuración actual. La activación general queda
  pendiente de verificar el visor en Safari/iOS, con HTTPS y con el navegador de un dispositivo real.
- **Visor PDF deshabilitado.** Firefox dejó el marco vacío cuando el navegador tenía deshabilitado su
  visor integrado. AXON marcó el documento como listo. Se observó el mismo comportamiento con la
  configuración actual y con COEP.
- **Avisos informativos.** En el detalle y la descarga autenticada del documento se observó `Cache-Control: no-store`.
  La cookie `JSESSIONID` tenía `HttpOnly` y `SameSite=Lax` en localhost. Al devolver un formulario de registro
  con error de confirmación, el servidor escapó `&`, `<` y `>` en el nombre y dejó vacía la contraseña.

La evidencia de ZAP de la sección anterior corresponde a las ejecuciones del PR #5. El lanzador de
Selenium se verificó en Linux. La ejecución en Windows queda por comprobar.
