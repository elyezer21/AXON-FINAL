# AXON · Especificación

Fuente de verdad para la implementación. Si algo no está aquí, no está decidido.

---

## 1. Actores

**Paciente.** Dueño de la cartilla. Guarda registros, autoriza accesos, revoca, ve la bitácora.

**Profesional.** Tiene cuenta propia, identificada por su número de idoneidad. Canjea códigos.
No puede buscar pacientes.

---

## 2. Modelo de datos

```
paciente        id · cedula (único) · nombre · hash_clave · creado_en
profesional     id · idoneidad (único) · nombre · institucion · hash_clave · creado_en

registro        id · paciente_id · categoria · titulo · detalle
                fecha_documento · institucion_origen · procedencia
                creado_en · actualizado_en

documento       id · registro_id · nombre_original · tipo_mime
                ruta_almacen (uuid) · tamano_bytes · creado_en

permiso         id · paciente_id · codigo (único) · alcance (set de categorías)
                proposito · creado_en · vence_en · estado
                profesional_id (nulo hasta el canje) · canjeado_en

emergencia_item id · paciente_id · registro_id

intento_fallido id · tipo_cuenta · identificador · origen · motivo · creado_en
                (solo inserción; RS-01, DEC-14)

bitacora        id · paciente_id · tipo_evento · profesional_id (nulo)
                permiso_id (nulo) · categorias · detalle · creado_en
```

**Enumeraciones**

- `categoria`: `DIAGNOSTICOS`, `MEDICAMENTOS`, `LABORATORIOS`, `VACUNAS`, `OTROS`
- `procedencia`: `AUTODECLARADO`, `CON_DOCUMENTO`
- `estado` de permiso: `ACTIVO`, `REVOCADO`, `VENCIDO`
- `tipo_evento`: `PERMISO_CREADO`, `PERMISO_CANJEADO`, `CONSULTA`, `CONSULTA_DENEGADA`,
  `PERMISO_REVOCADO`, `EMERGENCIA`, `REGISTRO_ELIMINADO`, `SOLICITUD_AMPLIACION`

**Reglas del modelo**

- `procedencia` es derivada: `CON_DOCUMENTO` si existe documento asociado, si no `AUTODECLARADO`.
  No se escribe a mano.
- El estado `VENCIDO` se calcula comparando `vence_en` con el momento actual. No hay tarea
  programada que lo cambie en la base.
- Borrar un registro borra su documento pero **nunca** borra filas de `bitacora`.
- `bitacora` es de solo inserción. No hay endpoint de actualización ni de borrado.

---

## 3. Rutas

**Paciente** (requiere rol `PACIENTE`)

```
GET  /                          login del paciente
GET  /registro                  crear cuenta de paciente (público; HU-13)
GET  /novedades                 qué es AXON y qué cambió en cada sprint (público; HU-14)
GET  /ayuda                     guía de uso para paciente y profesional (público; HU-15)
GET  /recuperar                 recuperar la cuenta con el código de recuperación (público; HU-16)
POST /recuperar
GET  /cuenta/recuperacion       generar un código de recuperación nuevo (HU-16)
POST /cuenta/recuperacion
POST /registro
POST /login
POST /logout
GET  /cartilla                  listado agrupado por categoría
GET  /cartilla/nuevo            formulario
POST /cartilla/nuevo
GET  /cartilla/{id}             detalle del registro
GET  /cartilla/{id}/editar
POST /cartilla/{id}/editar
POST /cartilla/{id}/eliminar
GET  /documento/{id}            sirve el archivo; valida titularidad o permiso vigente
GET  /compartir                 selección de categorías y vigencia
POST /compartir
GET  /compartir/{permisoId}     el código generado
GET  /permisos
POST /permisos/{id}/revocar
GET  /emergencia
POST /emergencia
GET  /actividad
```

**Profesional** (requiere rol `PROFESIONAL`)

```
GET  /pro                       login profesional
POST /pro/login
GET  /pro/canjear               pantalla de inicio: un campo y nada más
POST /pro/canjear
GET  /pro/consulta/{permisoId}  categorías autorizadas
GET  /pro/consulta/{permisoId}/{categoria}   deniega si está fuera del alcance
POST /pro/consulta/{permisoId}/solicitar/{categoria}
GET  /pro/emergencia            cédula + motivo
POST /pro/emergencia
GET  /pro/emergencia/{pacienteId}
```

No existe `/pro/pacientes` ni nada parecido. Si aparece en el código, está mal.

---

## 4. Código de autorización

Seis caracteres, con guion después del tercero: `AFT-UN4`.

Alfabeto permitido, pensado para dictarse en voz alta:

```
ABCDEFGHJKLMNPQRSTUVWXYZ234679
```

Se excluyen la `I` y la `O` (se confunden con 1 y 0) y los dígitos `0`, `1`, `5`, `8`.
Treinta símbolos, treinta a la sexta combinaciones.

El canje no distingue mayúsculas ni exige el guion.

---

## 5. Requisitos funcionales

| ID | Requisito |
|---|---|
| RF-01 | Autenticar al paciente antes de dar acceso a su cartilla |
| RF-02 | Autenticar al profesional antes de permitir canje o consulta |
| RF-03 | Crear registros con categoría, fecha, origen y documento opcional |
| RF-04 | Presentar la cartilla agrupada por categoría y ordenada por fecha descendente |
| RF-05 | Permitir al titular corregir y eliminar sus registros |
| RF-06 | Configurar el contenido de la ficha de emergencia |
| RF-07 | Crear permisos con categorías seleccionadas y vigencia definida |
| RF-08 | Vincular el canje al profesional autenticado que lo usa |
| RF-09 | Entregar únicamente las categorías del permiso vigente |
| RF-10 | Revocar un permiso con efecto inmediato |
| RF-11 | Registrar consultas, canjes, revocaciones y denegaciones |
| RF-12 | Exponer al paciente una bitácora no editable |
| RF-13 | Mostrar la procedencia y abrir el documento original cuando exista |
| RF-14 | Permitir el acceso de emergencia con motivo declarado y notificación |
| RF-15 | Permitir al profesional solicitar la ampliación del alcance |
| RF-16 | Usar únicamente datos sintéticos |
| RF-17 | Permitir a la paciente crear su cuenta con cédula, nombre y clave, sin abrir sesión al crearla (HU-13, CR-14) |
| RF-18 | Mostrar sin sesión qué es AXON, cómo protege los datos y qué cambió en cada sprint (HU-14, CR-17) |
| RF-19 | Ofrecer sin sesión una guía de uso para paciente y profesional (HU-15, CR-17) |
| RF-20 | Permitir a la paciente recuperar su cuenta con un código de recuperación de un solo uso (HU-16, DEC-50) |
| RF-21 | Verificar al iniciar sesión que la idoneidad del profesional esté vigente en el registro oficial (HU-17, DEC-51) |

---

## 6. Requisitos de seguridad

| ID | Requisito |
|---|---|
| RS-01 | Autenticación, expiración de sesión y registro de intentos fallidos |
| RS-02 | Un paciente accede solo a su propia cartilla |
| RS-03 | Tener cuenta profesional no concede acceso a ninguna cartilla |
| RS-04 | El permiso se valida en el servidor antes de entregar datos |
| RS-05 | Ocultar elementos de interfaz no se considera control de acceso |
| RS-06 | Todo permiso tiene vigencia y es revocable con efecto inmediato |
| RS-07 | Bitácora de solo inserción |
| RS-08 | La ficha de emergencia expone solo lo que el paciente definió |
| RS-09 | Todo acceso de emergencia exige motivo y notifica al paciente |
| RS-10 | HTTPS y TLS donde el despliegue lo permita |
| RS-11 | Contraseñas con BCrypt |
| RS-12 | Validación de entrada en todas las rutas |
| RS-13 | Documentos sin dirección adivinable |
| RS-14 | Sin rutas de búsqueda ni consulta masiva de pacientes |
| RS-15 | Datos sintéticos |

---

## 7. Pantallas

Trece vistas del paciente (con el registro, CR-14) y siete del profesional. El diseño completo está en el PDF del equipo;
lo esencial para implementar:

**Paciente.** Login · Registro · Cartilla · Detalle de registro (con foto o con PDF) · Detalle con documento
que no carga · Detalle sin documento · Agregar · Compartir · Código generado · Permisos ·
Emergencia · Actividad.

**Profesional.** Login (fondo oscuro, distinto del paciente) · Canjear · Código inválido ·
Consulta autorizada · Categoría fuera del permiso · Confirmar emergencia · Ficha de emergencia
(único fondo pleno).

**Navegación del paciente:** barra permanente con Cartilla, Compartir, Permisos, Emergencia,
Actividad. El profesional no tiene barra.

**Detalles visuales que vienen de un requisito y no son decorativos:**

- La procedencia se distingue por el trazo de la etiqueta, no por el color. Punteado para
  autodeclarado, sólido para con documento.
- Al compartir se muestra qué queda fuera, no solo qué entra.
- La vista del profesional declara que la cartilla no es un expediente clínico completo.
- Si un documento no carga, los datos del registro siguen visibles y se ofrece reintentar.
- La ficha de emergencia usa fondo pleno para no confundirse con una consulta ordinaria.

---

## 8. Datos sintéticos de arranque

**Paciente.** Ana Cedeño, cédula `8-912-2043`, clave `axon1234`.
**Profesional.** Dra. Rivera, idoneidad `MED-4471`, Clínica del Este, clave `axon1234`.
**Segundo profesional.** Dr. Solís, idoneidad `MED-2210`, Laboratorio Santa Ana.

**Registros de Ana:**

| Categoría | Título | Fecha | Origen | Documento |
|---|---|---|---|---|
| DIAGNOSTICOS | Control prenatal, semana 24 | ago 2026 | Policlínica Villa Esperanza | sí, imagen |
| DIAGNOSTICOS | Dolor lumbar recurrente | may 2026 | sin institución anotada | no |
| MEDICAMENTOS | Losartán 50 mg | ene 2026 | Clínica del Este | sí, PDF |
| MEDICAMENTOS | Penicilina, alergia | mar 2024 | Centro de Salud de Chilibre | sí, imagen |
| LABORATORIOS | Hemograma completo | dic 2025 | Laboratorio Santa Ana | sí, PDF |
| VACUNAS | Influenza, dosis anual | sep 2026 | Policlínica Villa Esperanza | sí, imagen |
| OTROS | Constancia de atención | jul 2026 | Clínica del Este | no |

Los archivos de ejemplo son imágenes y PDF generados por el equipo, no documentos reales.

---

## 9. Decisiones de diseño (antes pendientes; todas resueltas al cierre del Sprint 10)

1. **Cómo identifica el profesional al paciente en una emergencia.** Resuelta en DEC-45: cédula exacta, motivo y
   confirmación, sin buscador, con límite de intentos para impedir la enumeración.
2. **Cómo se entrega la notificación de acceso de emergencia.** Resuelta en DEC-46: aviso dentro de la aplicación,
   visible en Actividad. El correo sigue fuera del alcance.
3. **Recuperación de cuenta del paciente.** Resuelta en DEC-50: código de recuperación de un solo uso que la
   paciente recibe al crear su cuenta (solo se guarda su hash BCrypt). El cifrado en reposo con clave derivada no
   forma parte del MVP.
4. **Verificación de la idoneidad profesional.** Resuelta en DEC-51: al iniciar sesión se consulta la copia local
   del registro oficial (`registro_idoneidad`); solo entra una idoneidad VIGENTE.
