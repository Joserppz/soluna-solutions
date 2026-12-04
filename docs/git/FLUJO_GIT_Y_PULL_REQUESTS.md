# Flujo de Git: Ramas por Historia/Tarea Padre, Subtareas y Pull Requests (SCRUM-65 / SCRUM-108)

Este documento registra la estrategia de ramificación por **Historia o Tarea Padre de Jira** aplicada en el repositorio `Joserppz/soluna-solutions`. Cada rama lleva el nombre de la **Historia o Tarea** (ej. `SCRUM-11`) y dentro de ella se sube el commit y parche de su **Subtarea de Frontend** (ej. `SCRUM-66`).

## 1. Mapa de Ramas por Historia/Tarea Padre y su Subtarea

| Orden | Rama Git (Historia / Tarea) | Subtarea en el Commit | Archivo de Parche (`.patch`) | Mensaje de Commit Semántico | PR Sugerido hacia `main` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **01** | `SCRUM-64` | `SCRUM-105` | `01-RAMA-SCRUM-64__subtarea-SCRUM-105.patch` | `feat(SCRUM-64/SCRUM-105): alinear tipos, contratos DTO y migraciones con el modelo de datos C4` | `PR: [SCRUM-64] Arquitectura C4 y contratos de datos (SCRUM-105)` |
| **02** | `SCRUM-58` | `SCRUM-87` | `02-RAMA-SCRUM-58__subtarea-SCRUM-87.patch` | `feat(SCRUM-58/SCRUM-87): integrar servicios de login, pacientes, usuarios y bitacora con API FastAPI` | `PR: [SCRUM-58] Integración E2E login y pacientes con API (SCRUM-87)` |
| **03** | `SCRUM-11` | `SCRUM-66` | `03-RAMA-SCRUM-11__subtarea-SCRUM-66.patch` | `feat(SCRUM-11/SCRUM-66): implementar validaciones de entrada, control de intentos y autenticacion API en LoginView` | `PR: [SCRUM-11] RF01 Inicio de sesión administrativo (SCRUM-66)` |
| **04** | `SCRUM-12` | `SCRUM-67` | `04-RAMA-SCRUM-12__subtarea-SCRUM-67.patch` | `feat(SCRUM-12/SCRUM-67): gestionar expiracion de sesion JWT, alerta de inactividad, renovacion y cierre de sesion` | `PR: [SCRUM-12] RNF02 Sesiones, tokens JWT y cierre de sesión (SCRUM-67)` |
| **05** | `SCRUM-13` | `SCRUM-68` | `05-RAMA-SCRUM-13__subtarea-SCRUM-68.patch` | `feat(SCRUM-13/SCRUM-68): ampliar formulario de pacientes con anamnesis digital, validaciones y sincronizacion API` | `PR: [SCRUM-13] RF02 Fichas de pacientes y anamnesis digital (SCRUM-68)` |
| **06** | `SCRUM-123` | `SCRUM-138` | `06-RAMA-SCRUM-123__subtarea-SCRUM-138.patch` | `feat(SCRUM-123/SCRUM-138): aplicar proteccion de datos clinicos, control de consentimiento y estados de acceso en el sistema` | `PR: [SCRUM-123] RNF06 Proteger datos y consentimiento de pacientes (SCRUM-138)` |
| **07** | `SCRUM-129` | `SCRUM-161` | `07-RAMA-SCRUM-129__subtarea-SCRUM-161.patch` | `feat(SCRUM-129/SCRUM-161): alinear pantalla de usuarios y roles con Jira y conectar con API REST` | `PR: [SCRUM-129] RF11 Gestionar usuarios y roles (SCRUM-161)` |
| **08** | `SCRUM-135` | `SCRUM-179` | `08-RAMA-SCRUM-135__subtarea-SCRUM-179.patch` | `feat(SCRUM-135/SCRUM-179): implementar bitacora de auditoria de operaciones sensibles con control de rol Administrador y filtros` | `PR: [SCRUM-135] RF17 Auditoría de operaciones sensibles (SCRUM-179)` |
| **09** | `SCRUM-136` | `SCRUM-183` | `09-RAMA-SCRUM-136__subtarea-SCRUM-183.patch` | `feat(SCRUM-136/SCRUM-183): alinear pantallas, portal publico, inventario, donaciones y recorridos con RF01-RF17` | `PR: [SCRUM-136] Trazabilidad de pantallas y recorridos RF01–RF17 (SCRUM-183)` |
| **10** | `SCRUM-128` | `SCRUM-153` | `10-RAMA-SCRUM-128__subtarea-SCRUM-153.patch` | `feat(SCRUM-128/SCRUM-153): configurar parser TypeScript en ESLint, formatear con Prettier y agregar suite de pruebas unitarias` | `PR: [SCRUM-128] RNF11 ESLint, Prettier y pruebas de componentes (SCRUM-153)` |
| **11** | `SCRUM-59` | `SCRUM-91` | `11-RAMA-SCRUM-59__subtarea-SCRUM-91.patch` | `docs(SCRUM-59/SCRUM-91): documentar instalacion, ejecucion, roles y archivos .env.example del proyecto ASPAR` | `PR: [SCRUM-59] Documentación README y .env.example (SCRUM-91)` |
| **12** | `SCRUM-61` | `SCRUM-96` | `12-RAMA-SCRUM-61__subtarea-SCRUM-96.patch` | `ci(SCRUM-61/SCRUM-96): agregar pipeline de GitHub Actions con validaciones automaticas de lint, test y build` | `PR: [SCRUM-61] CI/CD pipeline, lint y pruebas automáticas (SCRUM-96)` |
| **13** | `SCRUM-190` | `SCRUM-194` | `13-RAMA-SCRUM-190__subtarea-SCRUM-194.patch` | `docs(SCRUM-190/SCRUM-194): agregar modelado BPMN 2.0 y revision de pasos de usuario contra la interfaz` | `PR: [SCRUM-190] Modelado de procesos BPMN 2.0 (SCRUM-194)` |
| **14** | `SCRUM-191` | `SCRUM-195` | `14-RAMA-SCRUM-191__subtarea-SCRUM-195.patch` | `docs(SCRUM-191/SCRUM-195): preparar wireframes identificables del portal publico y del panel administrativo` | `PR: [SCRUM-191] Wireframes del portal y del panel (SCRUM-195)` |
| **15** | `SCRUM-57` | `SCRUM-85` | `15-RAMA-SCRUM-57__subtarea-SCRUM-85.patch` | `docs(SCRUM-57/SCRUM-85): registrar capturas organizadas y recorrido de aceptacion del Sprint 1` | `PR: [SCRUM-57] Evidencias visuales y recorrido del Sprint 1 (SCRUM-85)` |
| **16** | `SCRUM-65` | `SCRUM-108` | `16-RAMA-SCRUM-65__subtarea-SCRUM-108.patch` | `docs(SCRUM-65/SCRUM-108): agregar plantilla de Pull Request y guia de flujo Git por ramas de historia/tarea` | `PR: [SCRUM-65] Flujo de Git: ramas por tarea, commits y PRs (SCRUM-108)` |

## 2. Opción A: Subir directamente las ramas de Historia/Tarea desde el ZIP actualizado

El archivo `soluna-solutions-ramas-por-tarea.zip` ya tiene creadas las **16 ramas por Historia/Tarea** (`SCRUM-11`, `SCRUM-12`, `SCRUM-13`, `SCRUM-123`, `SCRUM-128`, `SCRUM-129`, `SCRUM-135`, `SCRUM-57`, `SCRUM-58`, `SCRUM-59`, `SCRUM-61`, `SCRUM-64`, `SCRUM-65`, `SCRUM-136`, `SCRUM-190`, `SCRUM-191`). Solo necesitas ejecutar:

```bash
# Subir todas las ramas de Historia/Tarea al repositorio remoto en GitHub
git push -u origin SCRUM-64 SCRUM-58 SCRUM-11 SCRUM-12 SCRUM-13 SCRUM-123 SCRUM-129 SCRUM-135 SCRUM-136 SCRUM-128 SCRUM-59 SCRUM-61 SCRUM-190 SCRUM-191 SCRUM-57 SCRUM-65 --force-with-lease
```

## 3. Opción B: Aplicar los parches (`.patch`) creando cada rama de Historia/Tarea paso a paso

Si prefieres ir creando cada rama de **Historia/Tarea** sobre tu repositorio local aplicando su parche correspondiente:

```bash
# 1. Tarea SCRUM-64 (Subtarea SCRUM-105)
git checkout -b SCRUM-64 c81696e
git am parches-por-tarea-historia/01-RAMA-SCRUM-64__subtarea-SCRUM-105.patch

# 2. Tarea SCRUM-58 (Subtarea SCRUM-87)
git checkout -b SCRUM-58 SCRUM-64
git am parches-por-tarea-historia/02-RAMA-SCRUM-58__subtarea-SCRUM-87.patch

# 3. Historia SCRUM-11 (Subtarea SCRUM-66)
git checkout -b SCRUM-11 SCRUM-58
git am parches-por-tarea-historia/03-RAMA-SCRUM-11__subtarea-SCRUM-66.patch

# 4. Historia SCRUM-12 (Subtarea SCRUM-67)
git checkout -b SCRUM-12 SCRUM-11
git am parches-por-tarea-historia/04-RAMA-SCRUM-12__subtarea-SCRUM-67.patch

# 5. Historia SCRUM-13 (Subtarea SCRUM-68)
git checkout -b SCRUM-13 SCRUM-12
git am parches-por-tarea-historia/05-RAMA-SCRUM-13__subtarea-SCRUM-68.patch

# 6. Historia SCRUM-123 (Subtarea SCRUM-138)
git checkout -b SCRUM-123 SCRUM-13
git am parches-por-tarea-historia/06-RAMA-SCRUM-123__subtarea-SCRUM-138.patch

# 7. Historia SCRUM-129 (Subtarea SCRUM-161)
git checkout -b SCRUM-129 SCRUM-123
git am parches-por-tarea-historia/07-RAMA-SCRUM-129__subtarea-SCRUM-161.patch

# 8. Historia SCRUM-135 (Subtarea SCRUM-179)
git checkout -b SCRUM-135 SCRUM-129
git am parches-por-tarea-historia/08-RAMA-SCRUM-135__subtarea-SCRUM-179.patch

# 9. Tarea SCRUM-136 (Subtarea SCRUM-183)
git checkout -b SCRUM-136 SCRUM-135
git am parches-por-tarea-historia/09-RAMA-SCRUM-136__subtarea-SCRUM-183.patch

# 10. Historia SCRUM-128 (Subtarea SCRUM-153)
git checkout -b SCRUM-128 SCRUM-136
git am parches-por-tarea-historia/10-RAMA-SCRUM-128__subtarea-SCRUM-153.patch

# 11. Tarea SCRUM-59 (Subtarea SCRUM-91)
git checkout -b SCRUM-59 SCRUM-128
git am parches-por-tarea-historia/11-RAMA-SCRUM-59__subtarea-SCRUM-91.patch

# 12. Tarea SCRUM-61 (Subtarea SCRUM-96)
git checkout -b SCRUM-61 SCRUM-59
git am parches-por-tarea-historia/12-RAMA-SCRUM-61__subtarea-SCRUM-96.patch

# 13. Tarea SCRUM-190 (Subtarea SCRUM-194)
git checkout -b SCRUM-190 SCRUM-61
git am parches-por-tarea-historia/13-RAMA-SCRUM-190__subtarea-SCRUM-194.patch

# 14. Tarea SCRUM-191 (Subtarea SCRUM-195)
git checkout -b SCRUM-191 SCRUM-190
git am parches-por-tarea-historia/14-RAMA-SCRUM-191__subtarea-SCRUM-195.patch

# 15. Tarea SCRUM-57 (Subtarea SCRUM-85)
git checkout -b SCRUM-57 SCRUM-191
git am parches-por-tarea-historia/15-RAMA-SCRUM-57__subtarea-SCRUM-85.patch

# 16. Tarea SCRUM-65 (Subtarea SCRUM-108)
git checkout -b SCRUM-65 SCRUM-57
git am parches-por-tarea-historia/16-RAMA-SCRUM-65__subtarea-SCRUM-108.patch
```

## 4. Subtareas de Backend del Sprint 1 en sus ramas de Historia/Tarea (SCRUM-65 / SCRUM-107)

Las subtareas de Backend siguen la misma convención: cada función se trabaja en la **rama de su Historia o Tarea** (`SCRUM-XX`) con un commit por subtarea (`tipo(SCRUM-XX/SCRUM-YY): ...`). Las ramas se encadenan a partir de `Sprint1`, por lo que cada rama contiene a la anterior y **se suben sin `--force`**: son *fast-forward* de las ramas `SCRUM-*` que ya existen en GitHub.

| Orden | Rama (Historia / Tarea) | Subtarea de Backend | Commit | PR sugerido hacia `Sprint1` |
| :--- | :--- | :--- | :--- | :--- |
| **B01** | `SCRUM-64` | `SCRUM-104` | `feat(SCRUM-64/SCRUM-104): revisar entidades, relaciones y migraciones PostgreSQL para Supabase` | `[SCRUM-64] Modelo de datos y migración PostgreSQL/Supabase (SCRUM-104)` |
| **B02** | `SCRUM-128` | `SCRUM-152` | `feat(SCRUM-128/SCRUM-152): integrar Ruff, pytest y migraciones versionadas en el Backend` | `[SCRUM-128] RNF11 Ruff, pytest y migraciones versionadas (SCRUM-152)` |
| **B03** | `SCRUM-11` | `SCRUM-26`, `SCRUM-27` | `feat(SCRUM-11/SCRUM-26): ...` y `feat(SCRUM-11/SCRUM-27): ...` | `[SCRUM-11] RF01 Autenticación JWT y validación de credenciales (SCRUM-26, SCRUM-27)` |
| **B04** | `SCRUM-12` | `SCRUM-29` | `feat(SCRUM-12/SCRUM-29): aplicar expiracion y validacion de sesion JWT` | `[SCRUM-12] RNF02 Expiración y validación de sesión (SCRUM-29)` |
| **B05** | `SCRUM-13` | `SCRUM-31`, `SCRUM-32` | `feat(SCRUM-13/SCRUM-31): ...` y `feat(SCRUM-13/SCRUM-32): ...` | `[SCRUM-13] RF02 Modelo y CRUD de pacientes (SCRUM-31, SCRUM-32)` |
| **B06** | `SCRUM-123` | `SCRUM-137` | `feat(SCRUM-123/SCRUM-137): restringir datos clinicos y archivos privados de pacientes` | `[SCRUM-123] RNF06 Datos clínicos y archivos privados (SCRUM-137)` |
| **B07** | `SCRUM-129` | `SCRUM-160` | `feat(SCRUM-129/SCRUM-160): implementar administracion de usuarios y roles` | `[SCRUM-129] RF11 Administración de usuarios y roles (SCRUM-160)` |
| **B08** | `SCRUM-135` | `SCRUM-178` | `feat(SCRUM-135/SCRUM-178): registrar auditoria de operaciones sensibles desde la capa de servicios` | `[SCRUM-135] RF17 Auditoría desde la capa de servicios (SCRUM-178)` |
| **B09** | `SCRUM-58` | `SCRUM-86` | `feat(SCRUM-58/SCRUM-86): confirmar contrato API para login y pacientes` | `[SCRUM-58] Contrato API login y pacientes (SCRUM-86)` |
| **B10** | `SCRUM-59` | `SCRUM-90` | `docs(SCRUM-59/SCRUM-90): ...` y `fix(SCRUM-59/SCRUM-90): ...` | `[SCRUM-59] Arranque de API, base de datos y migraciones (SCRUM-90)` |
| **B11** | `SCRUM-61` | `SCRUM-95` | `ci(SCRUM-61/SCRUM-95): automatizar pruebas de API del Backend en GitHub Actions` | `[SCRUM-61] CI de pruebas de API (SCRUM-95)` |
| **B12** | `SCRUM-136` | `SCRUM-182` | `docs(SCRUM-136/SCRUM-182): alinear servicios, datos y endpoints del Backend con el SRS` | `[SCRUM-136] Trazabilidad Backend con el SRS (SCRUM-182)` |
| **B13** | `SCRUM-190` | `SCRUM-193` | `docs(SCRUM-190/SCRUM-193): validar reglas, datos y servicios del Backend en el BPMN` | `[SCRUM-190] Validación BPMN del Backend (SCRUM-193)` |
| **B14** | `SCRUM-191` | `SCRUM-197` | `docs(SCRUM-191/SCRUM-197): validar campos, permisos y mensajes ...` | `[SCRUM-191] Campos, permisos y mensajes vs. modelo de datos (SCRUM-197)` |
| **B15** | `SCRUM-57` | `SCRUM-84` | `docs(SCRUM-57/SCRUM-84): registrar evidencias de API, persistencia y seguridad del Backend` | `[SCRUM-57] Evidencias del Backend (SCRUM-84)` |
| **B16** | `SCRUM-65` | `SCRUM-107` | `docs(SCRUM-65/SCRUM-107): trabajar cada funcion en rama propia y enlazar el PR` | `[SCRUM-65] Flujo Git del Backend y enlace de PR (SCRUM-107)` |

### 4.1 Trabajar una función en su rama y enlazar el PR

```bash
git fetch origin
git checkout SCRUM-13            # rama de la Historia
# ... cambios de la subtarea ...
git add Backend/
git commit -m "feat(SCRUM-13/SCRUM-32): implementar CRUD y validaciones de pacientes"
git push origin SCRUM-13
```

1. En GitHub: **Pull requests → New pull request**, con *base* `Sprint1` y *compare* `SCRUM-13`.
2. Título: `[SCRUM-13] RF02 Modelo y CRUD de pacientes (SCRUM-31, SCRUM-32)`.
3. Completa la plantilla `.github/pull_request_template.md`, indicando la subtarea de Backend.
4. Si Jira está conectado con GitHub, la clave `SCRUM-XX` en la rama, el commit y el título enlaza el PR con la incidencia automáticamente. Si no, pega la URL del PR en el campo *Development* de la subtarea.
5. Fusiona solo con los checks `ASPAR CI/CD — Backend` y `Frontend` en verde.

Como las ramas están encadenadas, fusionar el PR de `SCRUM-65` en `Sprint1` incorpora todas las subtareas de Backend. Si se prefiere revisar por partes, se fusionan en el orden B01 → B16.

## 5. Convención de Git del proyecto (SCRUM-65 / SCRUM-109)

### 5.1 Ramas

| Rama | Uso | Se integra en |
| :--- | :--- | :--- |
| `main` | Versión entregada al cierre de cada sprint | — |
| `SprintN` (por ejemplo `Sprint1`) | Integración de todo el trabajo del sprint | `main`, con un PR al cierre del sprint |
| `SCRUM-XX` | Historia o tarea padre de Jira; contiene los commits de todas sus subtareas (Frontend, Backend y verificación) | `SprintN`, por PR |

- El nombre de la rama es **exactamente** la clave de Jira (`SCRUM-11`, no `scrum-11` ni `feature/login`).
- Una rama nueva siempre sale de la rama del sprint actualizada: `git fetch origin && git checkout -b SCRUM-XX origin/Sprint1`.

### 5.2 Commits

Formato: `tipo(SCRUM-XX/SCRUM-YY): descripción en infinitivo y minúsculas`

| Parte | Regla | Ejemplo |
| :--- | :--- | :--- |
| `tipo` | `feat` (funcionalidad), `fix` (corrección), `test` (pruebas o verificación), `docs` (documentación), `ci` (pipelines), `refactor`, `chore` | `test` |
| `SCRUM-XX` | Historia o tarea padre (la rama) | `SCRUM-11` |
| `SCRUM-YY` | **Una** subtarea por commit | `SCRUM-28` |
| Descripción | Qué cambia, sin punto final; el cuerpo explica el porqué | `registrar la verificacion del flujo de inicio de sesion` |

- Un commit por subtarea. Si una subtarea necesita una corrección y su evidencia, se hacen dos commits con la misma clave (por ejemplo `fix(SCRUM-58/SCRUM-88)` y `test(SCRUM-58/SCRUM-88)`).
- Sin claves sueltas ni mensajes genéricos («Cambios frontend», «arreglos»).
- El autor del commit es la persona responsable de la subtarea en Jira.

### 5.3 Pull Requests

1. **Título:** `[SCRUM-XX] Requisito o tarea (SCRUM-YY, SCRUM-ZZ)`.
2. **Descripción:** la plantilla `.github/pull_request_template.md` completa, con las subtareas de Frontend, Backend y verificación que incluye.
3. **Checks:** `ASPAR CI/CD — Frontend` y `ASPAR CI/CD — Backend` en verde, incluida la cobertura mínima de 70%.
4. **Fusión:** con *Create a merge commit* (no *squash*), para conservar un commit por subtarea y su enlace con Jira.
5. Al cerrar el sprint: PR `SprintN` → `main` con el resumen del sprint.

### 5.4 Enlace con Jira

Con la aplicación **GitHub for Jira** instalada, Jira enlaza automáticamente en el panel *Development* de cada incidencia toda rama, commit o PR cuyo nombre o mensaje contenga su clave. Por eso cada commit lleva la clave de la historia **y** de la subtarea. Si la aplicación no está instalada, se pega la URL del PR en el campo *Development* o en un comentario de la subtarea.

## 6. Verificación de la trazabilidad Jira ↔ Git del Sprint 1 (SCRUM-65 / SCRUM-109)

Revisión del historial de `Sprint1` (commits desde `main`) contra las subtareas del sprint. **F** = Frontend, **B** = Backend, **V** = verificación.

| Historia / Tarea | F | Commit F | B | Commit(s) B | V | Commit(s) V |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| SCRUM-11 RF-01 | 66 | `714c834`, `d03fd2b` | 26, 27 | `3837b4a`, `a53aa15` | 28 | `6c7da71` |
| SCRUM-12 RNF-02 | 67 | `ac68956`, `d03fd2b` | 29 | `9554351` | 30 | `eb33c87` |
| SCRUM-13 RF-02 | 68 | `1c5889e` | 31, 32 | `b87317a`, `5363bf4` | 69 | `54ca7a1` |
| SCRUM-123 RNF-06 | 138 | `1fd6560` | 137 | `c604b21` | 139 | `0f7e240` |
| SCRUM-128 RNF-11 | 153 | `34c86a7`, `d03fd2b` | 152 | `69f158c` | 154 | `fc453e6` |
| SCRUM-129 RF-11 | 161 | `882e430` | 160 | `666819e` | 162 | `434e8de` |
| SCRUM-135 RF-17 | 179 | `0be748d` | 178 | `683937c` | 180 | `40c98dd` |
| SCRUM-57 Aceptación | 85 | `2f30c71` | 84 | `1501a2d` | 83 | `fe1def6` |
| SCRUM-58 Integración | 87 | `ee239c2` | 86 | `de83080` | 88 | `12554ee`, `2c5871b` |
| SCRUM-59 README y `.env` | 91 | `370bd02` | 90 | `1d2079a`, `1a80557` | 89 | `9a4cadd` |
| SCRUM-61 CI/CD | 96 | `f9e933d`, `195a8be` | 95 | `e6dac07` | 97 | `f3c325f` |
| SCRUM-64 C4 y datos | 105 | `8af4ccf` | 104 | `e866c85` | 106 | `4b49f40` |
| SCRUM-65 Flujo de Git | 108 | `6029eba` | 107 | `f28b4e3` | 109 | `5c9bc37` |
| SCRUM-136 Trazabilidad | 183 | `43f1454` | 182 | `bce54ef` | 181 | `6b47730` |
| SCRUM-190 BPMN | 194 | `92c47e1` | 193 | `b7e4809` | 192 | `ef89a01` |
| SCRUM-191 Wireframes | 195 | `7c987c6` | 197 | `319a8e6` | 196 | `03c3600` |

**Resultado:** las **50 subtareas** del Sprint 1 (16 de Frontend, 18 de Backend y 16 de verificación) tienen al menos un commit con su clave en `Sprint1`. Los commits de corrección posteriores llevan la misma clave de su subtarea.

### 6.1 Observaciones

| # | Observación | Impacto | Acción |
| :--- | :--- | :--- | :--- |
| 1 | Los 4 primeros commits del frontend (`5f7636c`, `c0b4b0e`, `d84a82f`, `c81696e`) usan «Cambios frontend SCRUM-…», sin tipo ni historia | Jira los enlaza a la subtarea, pero no a la historia | Ninguna (ya están en el historial); aplicar la convención 5.2 desde ahora |
| 2 | `d03fd2b` usa tres claves (`SCRUM-153/SCRUM-66/SCRUM-67`) en un mismo commit | Un solo commit aparece en tres subtareas | Un commit por subtarea (5.2) |
| 3 | Los commits del Frontend llegaron a `Sprint1` al crear la rama desde `SCRUM-65`, **sin PR** | Sus subtareas no tienen PR enlazado | El PR de cierre `Sprint1` → `main` los incluye; usar PR siempre (5.3) |
| 4 | El PR #4 (`SCRUM-65` → `Sprint1`) se tituló «Scrum 65», sin descripción, y agrupa las 19 subtareas de Backend | Las 16 historias del Backend enlazan al mismo PR y la revisión fue en bloque | Título y plantilla según 5.3; un PR por historia cuando sea posible |
| 5 | Las subtareas de verificación no tenían commits | No aparecían en el panel *Development* de Jira | Resuelto: un commit por subtarea (`434e8de` a `fe1def6`) |
| 6 | Los 17 commits de verificación se subieron **directo a `Sprint1`**, sin PR | Como en la observación 3, esas subtareas no tienen PR enlazado | Se incluyen en el PR de cierre `Sprint1` → `main`; desde el Sprint 2, todo cambio entra por PR (5.3) |
| 7 | Desde el repositorio no se puede comprobar si Jira muestra los enlaces | — | Revisar en Jira el panel *Development* de 3 subtareas al azar (por ejemplo SCRUM-28, SCRUM-137 y SCRUM-161) |

## 7. Etiquetas de versión

Cada sprint cerrado tiene una etiqueta anotada con versión semántica. `sprintN-final` se conserva por compatibilidad y apunta al mismo commit.

| Versión | Commit | Sprint | Qué incluye |
| :--- | :--- | :--- | :--- |
| `v1.0` | `6fe8ee8` (`sprint1-final`, 28/10/2026) | Sprint 1 | Arquitectura, base de datos, acceso seguro, fichas, usuarios y bitácora |
| `v2.0` | `4c3ce1f` (`sprint2-final`, 13/11/2026) | Sprint 2 | API completa, todas las pantallas conectadas y despliegue |
| `v3.0` | Cierre de `Sprint3` en `main` (etiqueta `sprint3-final`) | Sprints 3 y 4 de Jira | Filtros y reportes en Excel y PDF, UML, pruebas unitarias y ajustes de diseño |

Para crearlas (una sola vez, la persona que integra):

```bash
git fetch origin --tags
git tag -a v1.0 sprint1-final -m "v1.0 — cierre del Sprint 1: arquitectura, BD y acceso seguro"
git tag -a v2.0 sprint2-final -m "v2.0 — cierre del Sprint 2: API completa y pantallas integradas"
git push origin v1.0 v2.0

# Al integrar Sprint3 en main con su Pull Request:
git checkout main && git pull
git tag -a v3.0 -m "v3.0 — cierre del Sprint 3: reportes, UML, pruebas unitarias y diseño"
git push origin v3.0
```

En GitHub, **Releases → Draft a new release** sobre cada etiqueta permite adjuntar las notas del sprint (el resumen de [docs/scrum/REGISTRO_DE_SPRINTS.md](../scrum/REGISTRO_DE_SPRINTS.md)).

## 8. Una identidad por persona

[`.mailmap`](../../.mailmap) une el nombre de usuario y el nombre real de una misma persona, así `git shortlog -sne` cuenta bien el aporte de cada integrante. Para que no aparezcan identidades nuevas, cada integrante configura una sola vez su nombre y su correo:

```bash
git config --global user.name "Nombre Apellido"
git config --global user.email "correo@ucb.edu.bo"
```

Es el mismo correo que tiene registrado en GitHub.
