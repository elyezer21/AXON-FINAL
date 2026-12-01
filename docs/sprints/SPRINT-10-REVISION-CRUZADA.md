# Sprint 10 · Revisión cruzada de PB-18, PB-21 y PB-22 (PB-25)

Lista preparada el 23 de noviembre (versión 1.0.0) y completada el 30 de noviembre de 2026 (versión 1.1.0). Cada
punto se comprobó leyendo el código y con sus pruebas: 307 unitarias y web y 38 Selenium en verde, ZAP 0 altas,
0 medias y 0 bajas. Elyezer aprobó lo que le tocaba revisar el 30 de noviembre. Lo que revisa Gabriel queda
verificado y él lo confirma con su aprobación en el PR del Sprint 10 en GitHub.

| PB | Autor principal | Revisor | Estado |
|---|---|---|---|
| PB-18 · Apertura de urgencias (HU-12) | María Ferrer | Gabriel Rivera | verificada; aprobación de Gabriel en el PR |
| PB-21 · Datos opcionales de emergencia (HU-06, CR-16) | María Ferrer | Elyezer Portillo | aprobada (30 nov) |
| PB-22 · Página de novedades (HU-14) | Gabriel Rivera | Elyezer Portillo | aprobada (30 nov) |
| PB-26 · Guía de uso (HU-15) | Elyezer Portillo | Gabriel Rivera | verificada; aprobación de Gabriel en el PR |
| PB-28 · Recuperación de cuenta (HU-16) | Elyezer Portillo | Gabriel Rivera | verificada; aprobación de Gabriel en el PR |
| PB-29 · Idoneidad vigente (HU-17) | Elyezer Portillo | Gabriel Rivera | verificada; aprobación de Gabriel en el PR |
| PB-30 · COEP y PDF aparte | Elyezer Portillo | Gabriel Rivera | verificada; aprobación de Gabriel en el PR |

## PB-18 · `EmergencyAccessService`, `EmergencyAccessController`, V4

| # | Qué se verificó | Resultado |
|---|---|---|
| 1 | No hay búsqueda ni listado: solo cédula exacta normalizada con `Cedula.PATTERN` (DEC-45) | cumple |
| 2 | Motivo obligatorio de una lista cerrada; "Otro" exige detalle de 1 a 160 caracteres sin caracteres de control | cumple |
| 3 | Respuesta neutra igual para cédula inexistente, inválida o ficha vacía: no confirma que la paciente existe | cumple |
| 4 | Límite de 10 intentos por profesional y 30 por origen en 15 minutos, con candado transaccional contra ráfagas | cumple |
| 5 | El origen sale de `request.getRemoteAddr()`, no de una cabecera que el cliente pueda falsificar | cumple |
| 6 | El acceso se audita y notifica en Actividad antes de entregar la ficha; la auditoría no guarda datos clínicos ni teléfono (DEC-46) | cumple |
| 7 | Solo se entregan los registros elegidos para urgencias y los datos que la paciente marcó como visibles | cumple |
| 8 | Pruebas: `EmergencyAccessServiceTest`, `ConsultaWebTest` y Selenium `Cp14AccesoEmergenciaE2E` en verde | cumple |

**Observación (no bloquea):** los límites son constantes en el código. Para producción conviene llevarlos a
configuración y alertar cuando un profesional los alcanza.

## PB-21 · `EmergencyDetailsService`, `EmergencyPreviewController`, V3

| # | Qué se verificó | Resultado |
|---|---|---|
| 1 | Todos los campos son opcionales; grupo sanguíneo limitado a A±, B±, AB±, O± | cumple |
| 2 | Nombre ≤ 120 caracteres; teléfono validado con `[+0-9() .-]{7,30}` | cumple |
| 3 | Nada se muestra a urgencias sin la casilla de visibilidad de la paciente | cumple |
| 4 | La vista previa es privada de la paciente y muestra exactamente lo que vería urgencias | cumple |
| 5 | No duplica registros de la cartilla: alergias y medicamentos siguen referenciados (DEC-47) | cumple |
| 6 | Pruebas: `EmergencyDetailsServiceTest`, `FichaEmergenciaWebTest` y Selenium `Cp21DatosEmergenciaE2E` (CP-21) en verde | cumple |

**Observación (no bloquea):** el grupo sanguíneo es declarado por la paciente, no verificado clínicamente; la
ficha lo deja dicho (DEC-47).

## PB-22 y PB-26 · `/novedades` y `/ayuda`

| # | Qué se verificó | Resultado |
|---|---|---|
| 1 | Rutas públicas agregadas solo a `permitAll` de la cadena del paciente; todo lo demás sigue denegado | cumple |
| 2 | Texto fijo: no consultan la base ni muestran datos personales | cumple |
| 3 | CSP estricta sin estilos ni scripts en línea (verificado en CP-19 y CP-20) | cumple |
| 4 | Diseño adaptable a teléfono (una columna bajo 560 px) | cumple |

## PB-28 · `AccountRecoveryService`, `RecoveryController`, V5

| # | Qué se verificó | Resultado |
|---|---|---|
| 1 | Solo se guarda el hash BCrypt del código; el código se muestra una vez (registro, recuperación o desde la sesión) | cumple |
| 2 | El código usado deja de servir y se emite otro | cumple |
| 3 | El mismo aviso si la cédula no existe, si el código no coincide o si está bloqueada; comparación contra un hash señuelo para no delatar la cédula por tiempo | cumple |
| 4 | Cinco fallos en 15 minutos bloquean la cédula; cada fallo queda en `intento_fallido` | cumple |
| 5 | La clave nueva cumple las reglas del registro (8 caracteres, ≤ 72 bytes, distinta de la cédula) y la recuperación queda en la bitácora | cumple |
| 6 | Un profesional con sesión no entra a `/recuperar`; `/cuenta/recuperacion` exige rol paciente | cumple |
| 7 | Pruebas: `AccountRecoveryServiceTest`, `RecuperacionWebTest` y Selenium `Cp22RecuperarCuentaE2E` en verde | cumple |

## PB-29 · `ProfessionalUserDetailsService`, `RegistroIdoneidad`, V5

| # | Qué se verificó | Resultado |
|---|---|---|
| 1 | Solo entra una idoneidad VIGENTE; suspendida, vencida o ausente deja la cuenta deshabilitada | cumple |
| 2 | El aviso de error sigue siendo genérico y el intento queda anotado (`DisabledException`) | cumple |
| 3 | El repositorio del registro no tiene listados (RS-14) | cumple |
| 4 | Pruebas: `AccessControlTest` (CP-23) y Selenium `Cp23IdoneidadVigenteE2E` en verde | cumple |

## PB-30 · `SecurityConfig` y visor de PDF

| # | Qué se verificó | Resultado |
|---|---|---|
| 1 | `Cross-Origin-Embedder-Policy: require-corp` en las dos cadenas; ZAP ya no reporta la regla 90004 | cumple |
| 2 | El visor de PDF ofrece abrirlo aparte con la misma sesión, sin enlace público | cumple |
| 3 | La regresión Selenium completa (visor incluido) sigue en verde con COEP activo | cumple |
