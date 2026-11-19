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

## Criterios pendientes de cierre

- Ejecutar `mvn clean test` y `mvn verify -Pe2e` sobre el PR en entorno aislado, comparar pantallas móviles y formularios, verificar el cierre del diálogo profesional.
- El JavaScript de permisos ya no utiliza `bar.style.width`: las barras se sustituyeron por elementos `<progress>` y se actualiza su propiedad `value`. Verificar comportamiento en navegador y comparar el diseño con el original.
- Obtener un nuevo `zap-reporte.json` del commit posterior a este PR y comparar por identificador de alerta, riesgo y confianza.
- No dar por resueltos los dos hallazgos medios ni el bajo hasta verificación de la versión modificada. El job `zap-baseline` está configurado para fallar solo ante alertas altas.
