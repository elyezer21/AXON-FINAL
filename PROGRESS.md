# Progreso

El agente actualiza este archivo al cerrar cada hito. Es lo primero que se lee en una sesión nueva,
después de `AGENTS.md`. Manténlo corto: si crece más de dos páginas, resume los hitos viejos en una
línea cada uno. Las decisiones van en `docs/DECISIONES.md`, no aquí.

---

## Estado

**Último sprint con trabajo integrado** · [Sprint 10](docs/sprints/SPRINT-10.md) (cierre del proyecto). Versión 1.1.0 en
`main` de `elyezer21/AXON-FINAL`: backlog cerrado (30 de 30 PB hechos), 307 JUnit + 38 Selenium en verde, ZAP 0 altas, 0 medias
y 0 bajas, cobertura JaCoCo 93.6 % de líneas, Lighthouse 100 en las cuatro categorías y GitHub Actions en verde en cada push a
`main`. Release `v1.1.0` con el ZIP portable (doble clic en `INICIAR AXON.bat`).

| Hito | Estado | Commit |
|---|---|---|
| Organización del repo y flujo de trabajo | hecho | ver `git log` |
| H0 Esqueleto | hecho, en `main` (PR #5) | ver `git log` |
| H1 Identidad | hecho, en `main` (PR #5); Selenium de CP-01 y CP-03 en `main` (PR #25); archivos de ejemplo de PB-13 en `main` (PR #12, DEC-25) | ver `git log` |
| H1b Registro de paciente | hecho, en `main` (PR #6); Selenium de CP-17 en `main` (PR #25); reglas provisionales (DEC-17, P-15) | ver `git log` |
| H2 Cartilla | hecho, en `main` (PR #9); Selenium de CP-05 y CP-06 en `main` (PR #25); archivos de ejemplo de PB-13 en `main` (PR #12, DEC-25) | ver `git log` |
| H3 Permisos | hecho, en `main` (PR #16); Selenium de CP-08 y CP-11 en `main` (PR #25) | ver `git log` |
| H4 Canje y consulta | hecho, en `main` (PR #17); Selenium de CP-09, CP-10 y CP-11 en `main` (PR #25) | ver `git log` |
| H5 Bitácora | hecho, en `main` (PR #25), con su Selenium (CP-12) | ver `git log` |
| H6 Pruebas y pipeline | hecho, en `main` (PR #25); pipeline de GitLab en verde en `main` (258 pruebas) | ver `git log` |
| H7 Agregar un registro | hecho, en `main` (PR #13); Selenium de CP-04 y CP-05 en `main` (PR #25); tope y textos provisionales (P-18, P-07) | ver `git log` |
| H8 Corregir y eliminar | hecho, en `main` desde Sprint 6; Selenium CP-07 disponible | ver `git log` |
| H9 Emergencia | PB-17 hecho en Sprint 6; PB-18 y PB-21 integrados en Sprint 8, pruebas aprobadas, revisión cruzada por confirmar | PR #2 y #3 en `mariaafferrerv/AXON` |
| H10 Seguridad | ZAP en el pipeline y ajustes de CSP en `main`; 0 alertas altas, 0 medias y 1 baja (COEP) | `c8c75523` |
| H11 Transición (Sprint 9) | PB-22 página `/novedades`, PB-23 medición de rendimiento y PB-24 arranque sin instalación; p95 < 40 ms | `main` de AXON-FINAL |
| H12 Cierre (Sprint 10) | Versión 1.1.0: guía `/ayuda` (CP-20), recuperación de cuenta (PB-28, CP-22), idoneidad vigente (PB-29, CP-23), COEP y PDF aparte (PB-30, CP-24), datos de emergencia en Selenium (CP-21); 307 JUnit + 38 Selenium en verde; ZAP 0 altas, 0 medias y 0 bajas; revisión cruzada completada | hecho |

---

## Dónde quedó todo

El 19 de noviembre de 2026 se integraron a `main` los cambios de emergencia, el disparo manual del
espejo a GitLab y el refuerzo de CSP. La regresión pasó 279 pruebas unitarias y web y 35 Selenium,
incluido CP-14. La revisión de seguridad, sus evidencias y los datos por confirmar para el cierre
están en el [registro del Sprint 8](docs/sprints/SPRINT-8.md).

H0 y H1 (2026-09-28, Sprint 2) están en `main` por el PR #5: Spring Boot 3.5, migraciones V1 y V2, dos cadenas de
seguridad, logins y marco de navegación con el diseño v4 (DEC-09), sembrado `dev` provisional (DEC-15).

El 2026-10-05 (Sprint 3) quedó H1b, en `main` por el PR #6:
- `GET|POST /registro`: cédula, nombre, clave y confirmación, validadas en el servidor; BCrypt; no abre
  sesión y va al login con aviso; cédula repetida con mensaje neutro; profesional con sesión, 403.
- El "Registrarme" del paciente lleva a `/registro`; el del profesional sigue con el aviso (DEC-12).
- Reglas provisionales de P-15 en DEC-17. 42 pruebas en verde; probado contra Postgres en el 8081.
  El 2026-10-06 la cédula pasó a aceptar todas las variantes panameñas, normalizadas a mayúsculas (DEC-24).
- Decididos para más adelante: demo en vivo con hotspot (DEC-18) y consulta del profesional que se
  vacía sola al revocar (DEC-19, CR-15; mecanismo en P-16, antes de H4).

El 2026-10-06 (Sprint 3) quedó H2, en `main` por el PR #9 (PB-07 y PB-06):
- Cada registro abre `/cartilla/{id}`; `/documento/{uuid}` sirve el archivo solo a su dueña. Ajeno,
  inexistente, mal formado o borrado del disco: el mismo 404 (DEC-21). Solo PDF, JPEG, PNG y WebP.
- Visor con cargando, error con reintento y sin documento (DEC-22). Etiqueta con documento de borde sólido.
- El sembrado copia `src/main/resources/semilla/` al almacén, pero esa carpeta aún no existe (PB-13).
- 62 pruebas en verde; verificación de `PLAN.md` hecha contra Postgres con archivos puestos a mano.

El 2026-10-07 (Sprint 3) quedó PB-13, en `main` por el PR #12:
- `src/main/resources/semilla/`: 3 JPG y 2 PDF con la marca «SINTÉTICO», generados por `scripts/GenerarSemilla.java`.
- `DevDataSeeder` es el mecanismo definitivo en lugar de Flyway (DEC-25). En una base ya sembrada repone los
  archivos de Ana que falten, sin vaciarla. Solo lee de `semilla/` sus cinco nombres (guardián: path traversal).
- 98 pruebas en verde; en la app, los 5 documentos se sirven idénticos y uno borrado a mano vuelve al reiniciar.

El 2026-10-07 (Sprint 3) quedó H7 (PB-05), en `main` por el PR #13:
- `GET|POST /cartilla/nuevo` con el diseño v4: «Tomar la foto del papel» (`capture="environment"`) y «O adjunta otro
  archivo» (galería, archivos o PDF, DEC-27). Lo que falta se lista por su nombre y en orden; el botón dice si guarda con
  documento. El tipo sale del contenido (JPG, PNG, WebP o PDF), uno por registro, hasta 10 MB, guardado por UUID (DEC-26).
- 130 pruebas en verde; probado contra Postgres y en un iPhone real (cámara, galería y campo de fecha).
  Rango provisional de la fecha, 1900 a 2100 (P-20).

El 2026-10-12 (Sprint 4) quedó H3 (PB-09 y PB-11), en `main` por el PR #16:
- `GET|POST /compartir`, `GET /compartir/{id}`, `GET /permisos` y `POST /permisos/{id}/revocar` con el diseño v4 (DEC-29):
  categorías con su conteo, lo que queda fuera, 15 min, 2 horas o 24 horas, y el propósito; todo se revisa en el servidor.
- El código sale del alfabeto de ESPEC §4 con `SecureRandom` (CP-16). El estado se calcula con un `Clock` inyectable
  (DEC-28): vencido sin tocar la base. Revocar es un `UPDATE` que solo cambia un permiso vigente de la paciente.
- Crear y revocar escriben `PERMISO_CREADO` y `PERMISO_REVOCADO` en la bitácora (adelanto de PB-12; la vista llega en H5).
- 163 pruebas en verde; probado contra Postgres y en tamaño de teléfono.

El 2026-10-13 y 14 (Sprint 4) quedó H4 (PB-10 y PB-19), en `main` por el PR #17:
- `POST /pro/canjear`: sin distinguir mayúsculas ni exigir guion, liga el permiso al profesional y da un mensaje propio para
  inválido, vencido, revocado, ya canjeado por otro, vacío y tope (DEC-34). Tope de 10 fallos en 15 minutos (DEC-32).
- `/pro/consulta/{id}`: solo las categorías del permiso, filtradas en la consulta a la base. El aviso de que no es un
  expediente y el tiempo restante. Documento por `/pro/consulta/{id}/documento/{uuid}`. Cada 5 s pregunta su estado y,
  si el permiso se cortó, quita la cartilla sin recargar (DEC-30, CR-15).
- Lo fuera del alcance se deniega con la pantalla 18 y se anota; desde ahí, la solicitud de ampliación (DEC-33, PB-19).
  Canje, consulta, documento, denegación (incluidos los códigos vencidos, revocados o ajenos, DEC-31) y solicitud van a la bitácora.
- 216 pruebas en verde; contra Postgres, el HTML de un permiso de Medicamentos no trae nada de Laboratorios, y revocar
  vació la consulta abierta en el navegador en menos de 6 segundos.

El 2026-10-20 (Sprint 5) quedó H5 (PB-12), en `main` por el PR #25:
- `GET /actividad` con el diseño v4: la bitácora de la paciente de la sesión, de la más reciente a la más antigua, con
  quién, qué vio y cuándo. `ActivityService` junta en un lugar la lectura de las filas que H3 y H4 ya escribían.
- Marcas de v4 por icono y etiqueta: lo tuyo, consulta autorizada, intento denegado, solicitud y emergencia (DEC-35, resuelve P-09).
- Solo GET: ni formularios ni botones en la página, y POST, PUT, PATCH o DELETE dan 405 o 404 (CP-12 por MockMvc; Selenium en H6).
- 227 pruebas en verde; contra Postgres, 94 entradas reales en orden, también en tamaño de teléfono.

El 2026-10-20 (Sprint 5) quedó H6 (PB-14 y PB-15), en `main` por el PR #25:
- `mvn verify -Pe2e` corre la suite Selenium de `src/test/java/pa/axon/e2e/` contra la app levantada (`-Daxon.e2e.url`):
  CP-01, 03, 04, 05, 06, 08, 09, 10, 11, 12 y 17, una clase por CP, con captura en `target/failsafe-reports/capturas` si falla.
  CP-02, 15, 16 y 18 siguen en las pruebas de servicios. CP-09 se mira en el HTML crudo y CP-11 sin recargar.
- `.gitlab-ci.yml` con `build`, `test`, `deploy-test` (levanta el jar y comprueba `/salud`) y `e2e`; el código llega a GitLab con
  `.github/workflows/espejo-gitlab.yml` (DEC-36, resuelve P-11), en `gitlab.com/grupo-axon/axon`. El primer pipeline completo
  (#2970181746) quedó en verde: 227 pruebas y 28 de Selenium.
- 227 pruebas y 28 de Selenium en verde contra Postgres; la suite se corrió tres veces seguidas sin fallos.
- `RecorridoFase1E2E` corre el recorrido de aceptación de `PLAN.md` de principio a fin (el guion del video de la Review).
  Fuentes e iconos alojados en `static/fonts/` (DEC-10): ninguna página pide nada a un tercero.
- Arreglos de H3 en `main` por el PR #24: el botón «Compartir mi cartilla» del menú en PC y el 500 de compartir sin
  propósito. Cierre del Sprint 5 (2026-10-21): horas en `horas_sprint5.json` (104.5 h), factura 006 (₦10,920; saldo
  ₦941,575), documento y presentación en `docs/entregas/sprint-5/`.

El 2026-10-26 (Sprint 6) quedó la parte de ZAP de H10 (PB-16), en la rama `pb-16-zap`:
- Etapa `security` en `.gitlab-ci.yml`: el job `zap-baseline` levanta el jar de `deploy-test` y corre el baseline de OWASP ZAP;
  guarda `zap-reporte.html` y `.json` y falla solo si hay riesgo alto (`ci/zap/`, DEC-43).
- Primer baseline en verde (pipeline #2991639392): 0 altos, 2 medios, 4 bajos y 3 informativos. La app ahora manda CSP,
  Permissions-Policy, COOP y CORP en las dos cadenas. Con ellas (pipeline #2991692202): 0 altos, 2 medios, 1 bajo y 62
  reglas que pasan. Los medios: un falso positivo (`<form method="dialog">`) y `style-src 'unsafe-inline'` de la CSP, por
  los estilos en línea de v4 (acción del Sprint 7); el bajo es COEP.

El 2026-10-26 (Sprint 6) quedó H8 (PB-08), en la rama `pb-08-corregir-eliminar` (sale de `pb-16-zap`):
- `GET|POST /cartilla/{id}/editar` corrige categoría, fecha y origen con las reglas y mensajes de agregar; el título no.
  Un registro sin documento adjunta ahí el papel (DEC-40) y su procedencia cambia sola; uno con documento no lo reemplaza.
- `Eliminar` del detalle pide confirmación (`?eliminar`) y solo el `POST /cartilla/{id}/eliminar` borra: el registro, su
  documento por cascada y el archivo después del commit. Se anota `REGISTRO_ELIMINADO`; nada anterior se toca.
- Fecha futura rechazada al crear y al corregir con su mensaje (DEC-39). Textos nuevos en UI.md §6 (DEC-37).
- 248 pruebas en verde; Selenium de CP-07 (3 pruebas, incluida la consulta del profesional que pierde el registro) contra
  Postgres; guardián APTO; revisado a 375 px.

El 2026-10-26 (Sprint 6) quedó la ficha configurable de H9 (PB-17), en la rama `pb-17-ficha-emergencia` (sale de `pb-08`):
- `GET|POST /emergencia` con la pantalla 12: cada registro de la paciente es una línea (categoría y título, DEC-42), el
  resumen dice lo único que verá urgencias mientras se marca y, vacía, que no se verá nada. Guarda exactamente lo marcado.
- `fichaParaUrgencias` deja lista la vista para HU-12 (PB-18): solo lo marcado, sin documentos; vacía, no lee registros (CP-13).
- Grupo sanguíneo y contacto de emergencia de v4 no están en el modelo: P-22. La suite Selenium completa (33) pasa
  con la CSP de PB-16.

Entregables en `docs/entregas/sprint-N/`, una subcarpeta por tipo (ver `docs/entregas/README.md`; fuera del repo
público). Se regeneran con `scripts/entregas/` (`python-docx`, `python-pptx`, `openpyxl`) y las capturas de cada sprint:
- **Facturas**, una por sprint en `sprint-N/factura/` (001 a 006). Las horas salen del Registro de horas de
  `sprint-4/factura/AXON_Costos_Sprints_0-4.xlsx` y son estimadas hasta el Sprint 3; en el Sprint 4, solo las de la
  Review, la Retro y los documentos. La 003 se corrigió el 19 de
  octubre: suma 43 horas del esqueleto, el ingreso y el diseño, que no estaban cobradas (Sprint 2: 122.5 horas).
  El 20 de octubre se reemitieron las cinco con la tarifa de consultoría por rol (₦1 = $1: PO ₦120, SM ₦110,
  Developer ₦100; antes ₦10 para todos), `scripts/entregas/revalorizar_costos.py`, que además agrega al Excel la hoja
  «Presupuesto por fases» (fase 1 ₦95,000, fase 2 ₦425,000, fase 3 ₦380,000, reserva ₦100,000). La 005 (Sprint 4) suma
  108.5 horas, ₦11,380.00. Acumulado ₦47,505.00 (50 % de la fase 1), saldo ₦952,495.00. Ese día también se
  intercambiaron los roles Scrum (María Product Owner, ₦120; Tiphany Scrum Master, ₦110) y se ajustaron las
  áreas: Justine backend y calidad, Andrés seguridad y DevOps, Hernán QA (`docs/EQUIPO.md` §2).
- **Sprint 2** (hecho el 19 de octubre): `documento/AXON_Sprint_2_v1.docx`, sobre el del Sprint 1 y con el estado al
  cierre del Sprint 2, y `presentacion/AXON_Sprint_2_Review.pptx` (11 diapositivas). Capturas de la app en `c8a4432`; la
  cartilla es solo la tarjeta de Diagnósticos por los registros «(prueba H7)», y el 403 es la del Sprint 3 (misma
  plantilla). La retro está reconstruida: la confirma el equipo.
- **Sprint 3**: `documento/AXON_Sprint_3_v1.docx`, `prototipo/AXON_Prototipo_Sprint_3.pdf` (recorrido con la paciente
  sintética Lucía Batista, `PE-8-2026`) y `presentacion/AXON_Sprint_3_Review.pptx` (16 diapositivas desde el 20 de octubre: se sumaron el sprint anterior, el
  Daily, las historias del sprint y la factura 004).
- En los documentos de los sprints 2 y 3 faltan los `_______` (encuesta, Planning Poker, acciones de la retro del
  Sprint 1, ceremonias, evidencia de la base) y la captura completa de la cartilla de Ana, que espera borrar sus 4
  registros «(prueba H7)». Sus retros y reflexiones son borrador.
- **Sprint 4**: `documento/AXON_Sprint_4_v1.docx`, `prototipo/AXON_Prototipo_Sprint_4.pdf` (compartir, canje, consulta,
  fuera del permiso y revocación, con Ana y la Dra. Rivera), `presentacion/AXON_Sprint_4_Review.pptx` y la factura 005.
  Las capturas las toma `scripts/entregas/capturar_sprint4.py` (Playwright con el Chrome instalado, contra la app
  corriendo); comparten Diagnósticos y Otros, las categorías de Ana sin registros «(prueba H7)». Review y Retro con
  fecha del 16; lo que dijeron el PO y la docente, la duración y la evidencia van en `_______`.
  La presentación se rehízo el 20 de octubre con la consigna del Sprint 4 (video de 6 minutos, 12 diapositivas): Daily,
  historias corregidas, matriz de triple restricción, indicadores GQM e ISO 25010 aplicados, impacto, evidencias y
  factura; las notas proponen quién habla en cada una. La evolución del MVP y el presupuesto son de la consigna del
  Sprint 5 y quedan para su entrega. Ese mismo día se le sumaron el sprint anterior, las historias del sprint y el
  plan del Sprint 5 (15 diapositivas). Desde el Sprint 3, toda presentación lleva: portada, sprint anterior, Daily
  (qué hicimos, qué haremos, qué problemas tuvimos), historias del sprint, el contenido, siguiente sprint y factura.
- **Sprint 6** (preparado el 26 de octubre, con fecha del 30): `documento/AXON_Sprint_6_v1.docx`,
  `presentacion/AXON_Sprint_6_Review.pptx` (12 diapositivas, 6 minutos, sin códigos en pantalla: van explicados en las notas), la factura 007 (74.5 h,
  ₦7,785, más ₦118 de gastos varios: ₦7,903; saldo ₦933,672) y `factura/AXON_Costos_Sprints_0-6.xlsx`. Desde el Sprint 6
  cada factura cobra también gastos varios (electricidad, internet, suscripciones, transporte, desgaste de equipos), en la
  hoja Otros costos con su desglose en la nota y en la factura como una sola fila. El Excel se amplió a diez sprints
  (`ampliar_costos.py`); `anotar_horas.py` y `generar_factura.py` sirven para los dos formatos. Las capturas
  (`capturar_sprint6.py`) usan una paciente sintética propia, Elena Vergara, para no mostrar los registros de prueba de
  Ana; cada corrida necesita una cédula nueva. Los textos de la Review y la Retro son la propuesta: el equipo los
  confirma el 30, y el documento da por fusionados los PR #28 a #32.

**Lo próximo:** fusionar en orden los PR #28 a #32 (y el #27), con quién revisó cada uno; la Review y la Retro del 30;
y la Planning del Sprint 7: PB-18 si se deciden P-01 y P-02, y las acciones de la retro del Sprint 6.
Abiertas: P-01 y P-02 (docente), P-22 (grupo sanguíneo y contacto en la ficha), P-05, P-08, P-12, P-15 y P-17.

---

## Deuda técnica

- Proteger `main` en `axon-team` (P-12). El camino de GitHub a GitLab CI quedó resuelto (DEC-36).
- Del guardián de acceso, para el despliegue: cookie `secure`, revocar `TRUNCATE` sobre las tablas de
  solo inserción, tope a los intentos fallidos y validación de longitud en servidor.
- Del guardián (H3): el `UPDATE` de `revoke` (dueña, estado y vigencia) no tiene prueba contra Postgres; se probó a
  mano con uno propio, uno revocado y uno inexistente. El tope de canjes por los 29 bits del código quedó en H4
  (DEC-32). Un choque de códigos entre dos solicitudes a la vez da 500 (lo frena el `UNIQUE`; probabilidad despreciable).
- Del guardián (H4), corregido: documento negado a la bitácora, bloqueo por profesional para el tope
  (`pg_advisory_xact_lock`), solicitud una vez por permiso y categoría, intento fallido en la transacción del canje. Queda:
  `GET /pro/consulta/{id}/{categoria}` anota una denegación sin CSRF (con `SameSite=Lax` solo desde un enlace, no desde
  un `<img>`); sondear ids de permisos ajenos da 404 sin rastro; ni el bloqueo ni las consultas por alcance tienen
  prueba contra Postgres (se probaron a mano).
- H4: en un panel de menos de 345 px la cabecera del profesional se desborda (en
  un teléfono de 375 px no). El botón «Pedir que agregue …» de la pantalla 18, que se salía a 375 px, quedó corregido en
  la rama `pb-19-boton-solicitud`.
- H3: «Alcance: laboratorios y estudios y vacunas» repite la «y» porque los nombres
  de las categorías la llevan (así lo arma v4); se verá con María en P-07.
- En la máquina de Hernán el 8080 lo ocupa un Tomcat 9 de Windows: AXON se levanta con `--server.port=8081`.
- Del guardián (H1b): limitar los registros por origen antes de cerrar P-15 (patrón de
  `LoginAttemptService`). El resultado del registro revela si una cédula tiene cuenta (DEC-17).
- Guía de la demo en vivo (DEC-18): hotspot, firewall, IP y qué dispositivo hace cada rol. Tarea `varios-`.
- H8: la suite e2e local falló una vez en el canje de CP-09 y CP-10 (la página no avanzó en 10 s con la máquina cargada); repetidas,
  pasan. Ojo con la acción 4 de la retro.
- H6: en GitLab, `main` quedó sin protección para que el espejo la copie (la protección real está en GitHub). Los
  runners de GitLab.com usan Docker (docker+machine): los servicios se ven por su alias, de ahí el puente socat.
  La suite e2e escribe en la base dev en cada corrida (permisos, registros «Prueba e2e …» y cuentas 9-…), y cada
  corrida le suma un canje fallido al Dr. Solís (tope DEC-32).
- H5: el disparador `bitacora_sin_cambios` no tiene prueba contra Postgres (RS-07 en la base solo por la migración). Las
  frases de Actividad son provisionales (P-07) y la emergencia solo se probó con datos simulados hasta H9.
- PB-13: que `tamano_bytes` se corrige al reponer no se comprobó contra Postgres (nada lo lee aún). Confirmar que
  la cédula `8-912-2043` de ESPEC §8, impresa en `semilla/` y pública, no es de una persona real.
- H7: una subida de más de 13 MB que se salta el aviso del navegador corta la conexión
  en lugar de mostrar el mensaje (DEC-38).
- H2: las consultas por dueña (`findByIdAndPatientId`, `findOwned`) no tienen prueba contra Postgres; hoy
  las cubren MockMvc y la prueba a mano. Tampoco `RecordRepository.delete` (H8): la cubre el Selenium de CP-07.
