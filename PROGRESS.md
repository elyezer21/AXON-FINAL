# Progreso

El agente actualiza este archivo al cerrar cada hito. Es lo primero que se lee en una sesión nueva,
después de `AGENTS.md`. Manténlo corto: si crece más de dos páginas, resume los hitos viejos en una
línea cada uno. Las decisiones van en `docs/DECISIONES.md`, no aquí.

---

## Estado

**Sprint actual:** 2 (`docs/sprints/SPRINT-2.md`). **Hito actual:** H2, sin empezar.

| Hito | Estado | Commit |
|---|---|---|
| Organización del repo y flujo de trabajo | hecho | ver `git log` |
| H0 Esqueleto | hecho, en la rama `pb-01-esqueleto-y-login` (falta PR) | ver `git log` |
| H1 Identidad | hecho, misma rama (falta PR); archivos de ejemplo aplazados a PB-13 (DEC-15) | ver `git log` |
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

El 2026-09-28 quedaron H0 y H1 en la rama `pb-01-esqueleto-y-login` (sin PR todavía):
- Proyecto Spring Boot 3.5 / Java 21, `/salud`, migraciones V1 (siete tablas) y V2 (`intento_fallido`).
- Dos cadenas de seguridad (paciente por cédula, profesional por idoneidad), 403 cruzado, sesión de 30 min.
- Diseño v4 en `static/css/axon.css` (DEC-09): logins, marco de navegación, cartilla real y marcos de
  Compartir, Permisos, Emergencia, Actividad y Canjear, que dicen en pantalla en qué hito se conectan.
- Botón "Registrarme" con aviso de fuera de alcance (DEC-12). Sembrado `dev` provisional (DEC-15).
- 26 pruebas en verde (`mvn test`, sin base). Verificación y revisión de acceso: sin bloqueos.

**Lo próximo:** H2 (Cartilla): detalle, visor y `/documento/{id}`; PB-13 trae los archivos de ejemplo.
Antes de H3, P-13 y la decisión del reloj inyectable. Sigue abierta P-05 (clave del Dr. Solís).

---

## Deuda técnica

- Proteger `main` en `axon-team` (P-12) y el camino de GitHub a GitLab CI (P-11).
- CP-01 y CP-03 (Selenium) sin automatizar: el montaje llega en H6. Hoy los cubren pruebas MockMvc.
- Fuentes e iconos vienen de Google Fonts: alojarlos en `/static` antes de H6 (DEC-10).
- Del guardián de acceso, para el despliegue: cookie `secure`, revocar `TRUNCATE` sobre las tablas de
  solo inserción, tope a los intentos fallidos y validación de longitud en servidor.
- El servicio de bitácora adelantado de PB-12 (`EQUIPO.md`, Andrés) aún no existe.
- En la máquina de Hernán el 8080 lo ocupa un Tomcat 9 de Windows: AXON se levanta con `--server.port=8081`.
