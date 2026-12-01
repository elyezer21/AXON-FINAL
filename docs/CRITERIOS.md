# AXON · Criterios de aceptación y casos de prueba

Esto es el oráculo. Una historia está terminada cuando **todos** sus criterios pasan, no cuando la
pantalla se parece al diseño.

Las historias marcadas **FASE 1** son las que tienen que quedar funcionando en esta entrega.

---

## HU-01 · Acceso a la cartilla · FASE 1

> Como paciente, quiero que solo yo pueda abrir mi cartilla, para que mi información médica no quede
> expuesta a quien tome mi teléfono.

1. Un visitante sin sesión que pide una ruta de la cartilla es redirigido y no ve contenido, ni
   siquiera parcial en el HTML.
2. Las credenciales inválidas no revelan cuál de los dos datos falló.
3. Una sesión expirada deja de dar acceso a las rutas protegidas.
4. Un paciente autenticado no puede abrir la cartilla de otro cambiando el identificador de la
   solicitud.
5. Los intentos fallidos quedan registrados.

---

## HU-02 · Cuenta profesional · FASE 1

> Como profesional de salud, quiero entrar con mi propia cuenta, para que cualquier consulta que
> haga quede asociada a mi identidad.

1. El profesional inicia sesión antes de poder canjear una autorización.
2. Una cuenta profesional sin autorización vigente no accede a ninguna cartilla.
3. La pantalla de ingreso profesional se distingue visualmente de la del paciente.
4. No existe ninguna ruta que permita buscar o listar pacientes.
5. La verificación de la idoneidad contra un registro externo queda fuera del alcance y se declara.

---

## HU-04 · Ver la cartilla · FASE 1

> Como paciente, quiero ver mi cartilla organizada, para encontrar rápido lo que me piden en la
> consulta.

1. Los registros se agrupan por categoría.
2. Dentro de cada categoría se ordenan de la fecha más reciente a la más antigua.
3. Cada registro muestra fecha, origen y procedencia.
4. Cuando no hay institución anotada, se muestra ese estado en lugar de un espacio vacío.
5. La vista es legible desde el navegador de un teléfono.
6. Una cartilla vacía muestra un estado inicial comprensible.
7. Si un documento no carga, los datos del registro siguen visibles y se ofrece reintentar.

---

## HU-07 · Autorizar · FASE 1

> Como paciente, quiero autorizar por categorías y por un tiempo limitado, para no tener que
> entregar toda mi cartilla.

1. El paciente marca una o más categorías.
2. Define una vigencia entre las opciones disponibles.
3. El sistema genera un código asociado exactamente a ese alcance.
4. La pantalla muestra qué categorías quedan fuera y que el profesional no las verá.
5. El código usa solo el alfabeto permitido, sin `I`, `O`, `0`, `1`, `5` ni `8`.
6. Vencida la vigencia el permiso deja de servir sin que el paciente intervenga.
7. La creación del permiso queda registrada.

---

## HU-08 · Canjear y consultar · FASE 1

> Como profesional de salud, quiero canjear una autorización después de entrar con mi cuenta, para
> consultar solo lo que el paciente decidió mostrarme.

1. El canje exige estar autenticado.
2. Al canjearlo, el permiso queda asociado a esa cuenta profesional.
3. Un código ya canjeado por otro profesional se rechaza.
4. Solo aparecen las categorías autorizadas. Las demás no se muestran, no se insinúan y **no viajan
   en el HTML**.
5. Un código inválido, uno vencido y uno revocado producen tres mensajes distintos, cada uno
   explicando qué ocurrió y qué hacer.
6. Al pedir una categoría fuera del alcance, el sistema explica qué sí fue autorizado y ofrece
   solicitar la ampliación.
7. El intento denegado queda registrado.
8. La vista declara de forma visible que la cartilla no es un expediente clínico completo.
9. El tiempo restante del permiso está a la vista.

---

## HU-09 · Revocar · FASE 1

> Como paciente, quiero revocar un permiso activo, para cortar un acceso que ya no quiero mantener.

1. Puede revocar cualquier permiso vigente desde su lista.
2. Tras la revocación, ese código deja de funcionar de inmediato.
3. Los estados activo, vencido y revocado se distinguen por marca y trazo, no solo por color.
4. La revocación queda registrada.
5. El historial de consultas anteriores no se elimina.
6. Si el profesional tiene la consulta abierta, deja de ver la cartilla sin recargar la página
   (CR-15). El corte lo decide el servidor; la pantalla solo se entera.

---

## HU-10 · Bitácora · FASE 1

> Como paciente, quiero ver quién consultó mi información, cuándo y qué recibió.

1. La bitácora lista los eventos del más reciente al más antiguo.
2. Cada consulta identifica al profesional, la fecha y hora, y las categorías entregadas.
3. También aparecen los intentos denegados, las revocaciones y las acciones del propio paciente.
4. Los accesos de emergencia se distinguen del resto.
5. El paciente no puede editar ni eliminar eventos desde la interfaz, ni existe endpoint para ello.

---

## HU-03 · Guardar un registro · fase 2

1. Acepta una imagen o un PDF y lo conserva asociado.
2. El paciente indica categoría, fecha e institución de origen.
3. Con documento queda `CON_DOCUMENTO`; sin documento queda `AUTODECLARADO`.
4. Un registro sin categoría o sin fecha no se guarda, y el sistema nombra el dato que falta.
5. El botón de guardar indica si el registro se guardará con documento o sin él.

## HU-05 · Corregir y eliminar · fase 2

1. Puede editar categoría, fecha y origen de un registro propio.
2. Puede eliminar un registro propio previa confirmación.
3. No puede modificar ni eliminar registros de otra cartilla.
4. La eliminación retira el registro de la cartilla y de los permisos vigentes.
5. La eliminación no borra los eventos que ya están en la bitácora.

## HU-06 · Configurar la ficha de emergencia · fase 2

1. El paciente elige línea por línea qué datos la componen.
2. El sistema le muestra el resumen de lo único que se verá.
3. Puede modificarla en cualquier momento.
4. Una ficha sin nada marcado no expone ningún dato.
5. La interfaz advierte que esa información quedará disponible sin código de por medio.

## HU-11 · Procedencia · fase 2 en su versión completa

1. Cada registro indica si es autodeclarado o si tiene documento.
2. Cuando hay documento, puede abrirse el original desde el registro.
3. La interfaz no presenta ambos niveles como equivalentes.
4. Si el documento no carga, los datos del registro siguen visibles.

## HU-12 · Abrir la ficha de emergencia · fase 2

1. Solo un profesional autenticado puede abrirla.
2. El sistema exige declarar un motivo antes de mostrar nada.
3. La vista se distingue claramente de una consulta ordinaria.
4. Solo se muestra lo que el paciente definió en HU-06.
5. El acceso queda registrado con la identidad del profesional y el paciente recibe una
   notificación.
6. Abrir la ficha no habilita el resto de la cartilla.

## HU-13 · Crear mi cuenta · FASE 1 (CR-14)

> Como paciente, quiero crear mi propia cuenta con mi cédula y una clave, para empezar a guardar mi
> cartilla sin depender de que alguien más me registre.

1. El formulario pide cédula, nombre y clave (con confirmación). Un dato faltante o inválido se
   nombra en el mensaje, nunca "campos obligatorios".
2. La validación se hace en el servidor; el navegador solo la anticipa.
3. La clave se guarda con BCrypt. Ni la clave ni su hash aparecen en la respuesta ni en el log.
4. Si la cédula ya tiene cuenta, el mensaje es neutro y no confirma que existe.
5. Al terminar, la paciente llega al login con un aviso de cuenta creada. Crear la cuenta no abre
   sesión.
6. La cuenta nueva entra por la misma puerta que las demás y su cartilla empieza vacía; no ve nada
   de otra paciente.
7. Un profesional autenticado no puede usar el registro para crear una cuenta de paciente.
8. No existe registro de profesionales: el botón del login profesional sigue avisando que queda
   fuera del alcance (DEC-12).

## HU-14 · Conocer AXON y sus cambios · Sprint 9 (CR-17)

> Como cliente o persona interesada, quiero ver qué es AXON, cómo protege los datos y qué cambió en cada
> sprint, sin crear una cuenta, para decidir si confío en la solución.

1. `/novedades` es pública: se ve sin sesión, y con sesión de paciente se ve igual.
2. Explica la regla de acceso mínimo, el vencimiento y la revocación, la bitácora y el acceso de urgencias.
3. Lista lo que cambió en cada sprint, del más reciente al más antiguo.
4. No muestra ningún dato de pacientes ni de profesionales.
5. Conserva la CSP estricta: ningún estilo ni script en línea.
6. El ingreso del paciente la enlaza.

## HU-15 · Aprender a usar AXON · Sprint 10 (CR-17)

> Como paciente o profesional, quiero una guía de uso dentro de la app, para saber qué hacer en cada
> pantalla sin depender de alguien del equipo.

1. `/ayuda` es pública y explica el uso del paciente (cuenta, cartilla, compartir, permisos, actividad,
   emergencia) y del profesional (entrar, canjear, urgencias).
2. Responde las preguntas frecuentes, incluida por qué el profesional no puede registrarse (DEC-12).
3. No muestra datos de pacientes y conserva la CSP estricta.
4. El ingreso y la página de novedades la enlazan.

## HU-16 · Recuperar mi cuenta · Sprint 10 (DEC-50)

> Como paciente, quiero recuperar el acceso a mi cuenta si olvido mi clave, sin perder mi cartilla y sin
> depender de alguien del equipo.

1. Al crear la cuenta veo una sola vez mi código de recuperación (12 caracteres en tres grupos).
2. En «¿Olvidaste tu clave?», con mi cédula, mi código y una clave nueva, la clave cambia y recibo otro código.
3. El código usado deja de servir. Si la cédula o el código no coinciden, el aviso no dice cuál falló.
4. Cinco intentos fallidos en 15 minutos bloquean esa cédula. Cada fallo queda anotado (RS-01).
5. El cambio queda en mi Actividad. Desde mi sesión puedo generar un código nuevo.

## HU-17 · Solo profesionales con idoneidad vigente · Sprint 10 (DEC-51)

> Como paciente, quiero que solo entren profesionales cuya idoneidad esté vigente en el registro oficial,
> para que nadie se haga pasar por médico.

1. Al entrar como profesional, AXON verifica la idoneidad en el registro oficial.
2. Si está suspendida, vencida o no figura, no entra, aunque la clave sea correcta.
3. El aviso es el mismo genérico y el intento queda anotado.

---

# Casos de prueba

La numeración CP-01 a CP-14 es la de la sección 3.4 del documento del Sprint 1, que manda
(`docs/DECISIONES.md`, DEC-03). CP-15 y CP-16 se agregaron en el Sprint 2 (`docs/CAMBIOS.md`, CR-13);
CP-17 y CP-18 también son del Sprint 2 (`docs/CAMBIOS.md`, CR-14).

Los de **fase 1** son los que el hito H6 tiene que dejar automatizados: CP-01, 02, 03, 05, 06, 08,
09, 10, 11, 12, 15, 16, 17 y 18. En fase 1, CP-05 se verifica con un registro sembrado sin documento; la
parte de crearlo sin documento llega con H7.

| ID | Qué verifica | HU | Tipo | Fase · Hito |
|---|---|---|---|---|
| CP-01 | Inicio de sesión del paciente con credenciales válidas e inválidas | HU-01 | Selenium | 1 · H1 |
| CP-02 | Abrir una cartilla ajena cambiando el identificador devuelve 404 | HU-01 | Servicios | 1 · H2 |
| CP-03 | Un profesional autenticado sin permiso no consulta ninguna cartilla | HU-02 | Selenium | 1 · H1 |
| CP-04 | Carga de un registro con documento de prueba y campos mínimos | HU-03 | Selenium | 2 · H7 |
| CP-05 | Un registro sin documento queda marcado y se muestra como autodeclarado | HU-03, HU-11 | Selenium | 1 · H2 (+H7) |
| CP-06 | La cartilla aparece agrupada por categoría y ordenada por fecha | HU-04 | Selenium | 1 · H2 |
| CP-07 | Eliminar un registro no borra los eventos de la bitácora | HU-05 | Servicios | 2 · H8 |
| CP-08 | Creación de permiso con alcance y vigencia, y código válido | HU-07 | Selenium | 1 · H3 |
| CP-09 | Canje del código y vista limitada al alcance autorizado | HU-08 | Selenium | 1 · H4 |
| CP-10 | Una categoría fuera del permiso se deniega, se explica y queda registrada | HU-08 | Selenium | 1 · H4 |
| CP-11 | Un permiso revocado deja de funcionar de inmediato, y la consulta que el profesional tenía abierta se vacía sola (CR-15) | HU-09 | Selenium | 1 · H3, H4 |
| CP-12 | La bitácora no se puede editar desde la interfaz | HU-10 | Selenium | 1 · H5 |
| CP-13 | Una ficha de emergencia vacía no expone ningún dato | HU-06 | Servicios | 2 · H9 |
| CP-14 | El acceso de emergencia exige motivo y genera notificación | HU-12 | Selenium | 2 · H9 |
| CP-15 | Adivinar la dirección de un documento devuelve 404 | HU-04, HU-11 | Servicios | 1 · H2 |
| CP-16 | El generador nunca produce I, O, 0, 1, 5 ni 8 en diez mil códigos | HU-07 | Servicios | 1 · H3 |
| CP-17 | Registro de la paciente: cuenta creada, va al login con aviso, entra con la clave y su cartilla está vacía; datos inválidos se nombran | HU-13 | Selenium | 1 · H1b |
| CP-18 | El registro guarda la clave con BCrypt, rechaza cédula repetida sin confirmarla y un profesional no puede usarlo | HU-13 | Servicios | 1 · H1b |
| CP-19 | La página `/novedades` es pública, muestra reglas de acceso e historial por sprint (incluido el Sprint 9), conserva la CSP estricta sin estilos en línea, no expone datos de pacientes y el ingreso la enlaza | HU-14 | Servicios | 9 · H11 |
| CP-20 | La guía `/ayuda` es pública, explica el uso del paciente y del profesional con preguntas frecuentes, conserva la CSP estricta, no expone datos y se enlaza desde el ingreso y las novedades | HU-15 | Servicios | 10 · H12 |
| CP-21 | Los datos opcionales de emergencia (grupo sanguíneo y contacto) solo llegan a urgencias si la paciente marca mostrarlos; al ocultarlos, urgencias deja de verlos | HU-06 | Selenium | 10 · H12 |
| CP-22 | Recuperación de cuenta: código al registrarse, clave nueva con cédula y código, código nuevo, entra con la clave nueva, Actividad lo muestra, el código usado no sirve y el aviso es genérico; bloqueo tras 5 fallos | HU-16 | Selenium + Servicios | 10 · H12 |
| CP-23 | Una idoneidad suspendida o ausente del registro no entra aunque la clave sea correcta; una vigente sí | HU-17 | Selenium + Servicios | 10 · H12 |
| CP-24 | Todas las respuestas llevan `Cross-Origin-Embedder-Policy: require-corp` y el visor de PDF ofrece abrirlo aparte | RNF seguridad | Servicios | 10 · H12 |

**CP-09 tiene una condición que no se ve en pantalla:** hay que comprobar que las categorías no
autorizadas tampoco viajan en el HTML servido. Se verifica sobre la respuesta cruda, no sobre lo que
el navegador muestra. Si el dato viaja y solo está oculto con CSS, el caso falla.
