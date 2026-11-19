# Sprint 8

**Evidencias verificadas el 19 de noviembre de 2026.** Periodo y compromiso de la Planning por confirmar.

El seguimiento del Sprint 7 priorizó integrar la ficha de emergencia y verificar las correcciones de seguridad. El incremento quedó en `main` con el merge `c8c75523`.

## Compromiso e integración

| Ítem | Puntos de referencia | Resultado verificado |
|---|---:|---|
| PB-18 · Apertura profesional de emergencia | 8, propuestos en Sprint 7 | PR #3 integrado. Los dos casos automatizados de CP-14 pasaron. Revisión cruzada y aprobación de seguridad por confirmar. |
| PB-21 · Datos opcionales de emergencia | Por estimar | PR #2 integrado. Pasaron cuatro pruebas de servicio. Caso de prueba formal y revisión cruzada por confirmar. |
| PB-16 · Seguimiento de OWASP ZAP | 5, contabilizados en Sprint 6 | PR #5 integrado. Se corrigieron los dos avisos medios. Sigue registrado el aviso bajo por COEP. |

## Registro de integración

| Fecha | Trabajo | Evidencia |
|---|---|---|
| 19-11-2026 | Se integraron las decisiones de emergencia, los datos opcionales y la apertura profesional. | [PR #1](https://github.com/mariaafferrerv/AXON/pull/1), [PR #2](https://github.com/mariaafferrerv/AXON/pull/2) y [PR #3](https://github.com/mariaafferrerv/AXON/pull/3) |
| 19-11-2026 | El espejo a GitLab admite ejecución manual. El job de espejo de `main` terminó con éxito. | [PR #4](https://github.com/mariaafferrerv/AXON/pull/4) y [job de espejo](https://github.com/mariaafferrerv/AXON/actions/runs/44549334381) |
| 19-11-2026 | Se integraron la CSP sin estilos en línea y el cierre del diálogo informativo con un botón. | [PR #5](https://github.com/mariaafferrerv/AXON/pull/5), [regresión](https://github.com/mariaafferrerv/AXON/actions/runs/44548171979) y [ZAP](https://github.com/mariaafferrerv/AXON/actions/runs/44548171837) |

## Métricas de cierre

| Métrica | Resultado |
|---|---|
| PB completados según la Definición de Hecho / comprometidos | _______. Hay dos ítems de emergencia integrados y con pruebas aprobadas. El compromiso de Planning y la revisión cruzada quedan por confirmar. |
| Puntos completados / comprometidos | _______. Los 8 puntos de referencia de PB-18 se mantienen pendientes para el cálculo oficial. PB-21 está por estimar. |
| Pruebas automatizadas aprobadas | 314 · 279 unitarias y web, 35 Selenium · 0 fallos. |
| Avisos en el ZAP baseline posterior a la corrección | 0 altas, 0 medias, 1 baja y 3 informativas. |
| Cambios de requisitos | CR-16, aprobado para el Sprint 7, se integró con PB-21. El registro de cambios del repositorio no incluye un CR nuevo para el Sprint 8. |
| Decisiones aplicadas | DEC-43 para ZAP y DEC-45, DEC-46 y DEC-47 para emergencia. |

## Trazabilidad y cambios

| Relación | Criterio o evidencia |
|---|---|
| HU-12 · PB-18 · CP-14 | El acceso profesional exige cédula exacta y motivo. El recuento de CP-14 registra dos pruebas aprobadas, incluida la comprobación del aviso en Actividad. |
| HU-06 · PB-21 · CR-16 y DEC-47 | La paciente decide si comparte grupo sanguíneo y Rh, nombre de contacto, relación y teléfono. La ampliación conserva su registro de estimación pendiente. |
| PB-16 · DEC-43 | La segunda ejecución de ZAP registró como aprobados el control de CSP y el del diálogo informativo. COEP quedó como aviso de riesgo bajo. |

## Ceremonias y revisión

| Registro | Fecha / responsable | Evidencia |
|---|---|---|
| Planning | _______ | Compromiso y puntos acordados por confirmar. |
| Sprint Review | _______ | Acta o evidencia de la demo por confirmar. |
| Retrospectiva | _______ | Acuerdos y responsables por confirmar. |
| Revisión cruzada | _______ | GitHub muestra los PR integrados. El equipo tiene por confirmar quién revisó y dónde quedó registrada la aprobación. |

## Retrospectiva · insumos para el equipo

- **Qué hicimos.** Integramos las funciones de emergencia y la corrección de los dos avisos medios de ZAP. La regresión aprobada cubrió el recorrido de acceso de emergencia.
- **Qué nos costó.** La CSP estricta requirió mover los estilos a CSS y ajustar las barras de tiempo. El visor y el diálogo se verificaron después del cambio.
- **Acuerdos y responsables.** _______

## Validación técnica adicional de Codex incorporada

- **PR #7 integrado en `main`:** incorporó `scripts/selenium-local.py`, una base PostgreSQL 17 y almacén de documentos temporales aislados para Selenium, con eliminación al terminar. La URL de E2E debe indicarse explícitamente para impedir pruebas accidentales contra la base de demostración.
- **Windows CI validado:** [GitHub Actions #44565091887](https://github.com/mariaafferrerv/AXON/actions/runs/44565091887) pasó **279 pruebas unitarias y web y 35 Selenium**, con cero fallos y errores y `BUILD SUCCESS`. Se corrigió una incompatibilidad entre ChromeDriver 156 y Chrome 158 del runner; esto demuestra ejecución Windows automatizada, no una ejecución manual en el equipo de la PO.
- **Linux y revisión visual:** las comprobaciones previas en Linux, Chromium y Firefox, a 375 y 1280 píxeles, se registran en `SPRINT-8-SEGURIDAD-ZAP.md`. La advertencia COEP queda abierta hasta comprobar compatibilidad en Safari/iOS bajo HTTPS.

## Defectos y limitaciones conocidas

| Identificador | Descripción | Evaluación / tratamiento |
|---|---|---|
| DEF-S8-01 | Firefox presenta un marco PDF vacío cuando el visor PDF integrado está deshabilitado, aunque AXON informa que el recurso está listo. | Reproducido con y sin COEP. Limitación de configuración del navegador; documentar alternativa de abrir/descargar archivo en una mejora de usabilidad sin ampliar ahora las historias médicas. |
| RIESGO-S8-COEP | Falta la cabecera COEP (`90004`, riesgo bajo de ZAP). | Verificadas configuraciones `require-corp` y `credentialless` en Chromium y Firefox. No activar globalmente antes de probar Safari/iOS, HTTPS y dispositivo físico. Mantener seguimiento documentado, sin afirmar corrección. |

## Evidencias y entrega

- El informe [Sprint 8 · Seguridad y ZAP](SPRINT-8-SEGURIDAD-ZAP.md) registra las alertas antes y después de la corrección. El escaneo baseline cubrió las páginas públicas del entorno de pruebas.
- El [seguimiento de validación local](https://github.com/mariaafferrerv/AXON/blob/c8ac9f397e7d990ad223ca93ecd4aa23ac2e3f9e/docs/sprints/SPRINT-8-SEGURIDAD-ZAP.md#seguimiento-local-del-sprint-8-19-11-2026) documenta el aislamiento de Selenium en Linux y la revisión visual en Chromium y Firefox.
- La factura y el Excel de costos quedan pendientes del registro de horas por integrante y actividad, los gastos aplicables y el saldo de apertura confirmado.
