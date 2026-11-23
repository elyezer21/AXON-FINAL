# Sprint 10 · Revisión cruzada de PB-18, PB-21 y PB-22 (PB-25)

Lista de verificación preparada el 23 de noviembre de 2026 sobre `main` de AXON-FINAL (versión 1.0.0).
Cada punto se comprobó leyendo el código y con sus pruebas. Para cerrar la Definición de Hecho, el revisor
indicado lo confirma con su aprobación en el PR del Sprint 10.

| PB | Autor principal | Revisor | Estado |
|---|---|---|---|
| PB-18 · Apertura de urgencias (HU-12) | María Ferrer | Gabriel Rivera | lista para aprobar |
| PB-21 · Datos opcionales de emergencia (HU-06, CR-16) | María Ferrer | Elyezer Portillo | lista para aprobar |
| PB-22 · Página de novedades (HU-14) | Gabriel Rivera | Elyezer Portillo | lista para aprobar |
| PB-26 · Guía de uso (HU-15) | Elyezer Portillo | Gabriel Rivera | lista para aprobar |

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
| 6 | Pruebas: `EmergencyDetailsServiceTest` y `FichaEmergenciaWebTest` en verde | cumple |

**Observación (no bloquea):** el grupo sanguíneo es declarado por la paciente, no verificado clínicamente; la
ficha lo deja dicho (DEC-47).

## PB-22 y PB-26 · `/novedades` y `/ayuda`

| # | Qué se verificó | Resultado |
|---|---|---|
| 1 | Rutas públicas agregadas solo a `permitAll` de la cadena del paciente; todo lo demás sigue denegado | cumple |
| 2 | Texto fijo: no consultan la base ni muestran datos personales | cumple |
| 3 | CSP estricta sin estilos ni scripts en línea (verificado en CP-19 y CP-20) | cumple |
| 4 | Diseño adaptable a teléfono (una columna bajo 560 px) | cumple |
