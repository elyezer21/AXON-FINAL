# AXON

Cartilla médica digital controlada por el paciente. Proyecto académico, UTP, grupo 1SF142.

**Lee este archivo completo al inicio de cada sesión. No leas nada más hasta saber qué hito toca.**
El estado actual está en `PROGRESS.md`. El plan está en `PLAN.md`. La especificación está en
`docs/ESPEC.md`.

---

## La regla que gobierna todo

> Tener cuenta profesional no da acceso a nada. Solo hay acceso cuando coinciden: profesional
> autenticado, permiso válido, categoría dentro del alcance, y vigencia activa.

Si una decisión de implementación choca con esta regla, gana la regla.

Corolarios que no se negocian:

- No existe ninguna ruta que busque o liste pacientes. Ninguna.
- El filtrado se hace en el servidor, antes de construir el modelo de la vista. Ocultar algo en
  la plantilla no es control de acceso.
- Todo acceso, denegación, canje y revocación se escribe en la bitácora.
- Los documentos no se sirven por URL adivinable; pasan por un controlador que valida sesión y
  titularidad o permiso vigente.

---

## Stack, y por qué

| Pieza | Elección | Por qué no se cambia |
|---|---|---|
| Lenguaje | Java 21 | Parte de la combinación evaluada del curso |
| Framework | Spring Boot 3.x | Idem |
| Vistas | Thymeleaf, renderizado en servidor | Selenium prueba el navegador; un SPA añadiría build y despliegue propios |
| Datos | PostgreSQL + Flyway | Migraciones versionadas |
| Seguridad | Spring Security, sesión con cookie | Sin JWT: no hay API pública |
| Pruebas | JUnit 5 + Selenium 4 | Combinación evaluada |
| Seguridad dinámica | OWASP ZAP baseline | Idem |
| CI | GitLab CI | Idem |
| Build | Maven | — |

**Prohibido:** React, Vue, Flutter, React Native, app nativa, JWT, Docker, Lombok.
Docker está excluido por decisión del equipo; el ambiente se levanta con Maven y un Postgres local.

---

## Convenciones

**Idioma.** Código, paquetes y clases en inglés. Rutas, textos de interfaz, nombres de tabla y
columnas en español. Es lo que ya está en la especificación y en el diseño.

**Identificadores de prueba.** Todo elemento con el que Selenium interactúa lleva
`data-testid="..."` en kebab-case. Nunca selectores por clase de estilo, texto o posición.
Ejemplos: `data-testid="campo-cedula"`, `data-testid="boton-canjear"`,
`data-testid="registro-3"`, `data-testid="alerta-fuera-de-alcance"`.

**Commits.** Uno por hito, en español, imperativo: `agrega canje de permiso y vista profesional`.

**Mensajes de error.** Nombran el dato que falta. Nunca "campos obligatorios".

**Nada de datos reales.** Todo el contenido de prueba es sintético.

---

## Cómo trabajar en este repo (importante para no gastar contexto)

1. **Un hito por sesión.** Al terminar, actualiza `PROGRESS.md`, haz commit, y cierra. No arranques
   el siguiente hito en la misma sesión.
2. **No leas archivos completos para orientarte.** Usa `grep`/`rg` con el símbolo que buscas.
   `docs/ESPEC.md` es la fuente de verdad; no hace falta releer el PDF de diseño.
3. **Antes de escribir código, di en dos líneas qué vas a tocar.** Si son más de cinco archivos,
   párate y pregunta.
4. **Al cerrar un hito, ejecuta su comando de verificación** (está en `PLAN.md`). Si falla, arréglalo
   antes de dar el hito por hecho.
5. **No refactorices lo que ya pasó su verificación** salvo que el hito actual lo exija.
6. **No inventes requisitos.** Si algo no está en `docs/ESPEC.md`, anótalo en `PROGRESS.md` bajo
   "Decisiones pendientes" y sigue con lo que sí está definido.

---

## Comandos

```
mvn spring-boot:run                      # levanta en :8080
mvn test                                 # unitarias y de servicios
mvn verify -Pe2e                         # suite Selenium (requiere app corriendo)
mvn flyway:migrate                       # migraciones
```

Emulador de Android: abrir Chrome dentro del emulador y entrar a `http://10.0.2.2:8080`.
Esa es la dirección con la que el emulador ve el localhost de la máquina anfitriona.

---

## Trampa conocida

`getUserMedia` exige HTTPS salvo en localhost, y `10.0.2.2` **no** cuenta como localhost. La captura
de foto se hace con `<input type="file" accept="image/*" capture="environment">`, que abre la cámara
del sistema sin pedir HTTPS. No intentes usar la API de cámara del navegador.
