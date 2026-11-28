# Fábrica de software — instrucciones del repositorio

Este repositorio usa el skill `software-factory` (ubicado en `.claude/skills/software-factory/`). Si tu entorno soporta skills, invoca `software-factory`. Si no, sigue este archivo: apunta a los mismos documentos y conserva el flujo y los gates.

## Principio rector

Produce artefactos en disco, no solo texto en la conversación. Respeta la estructura existente del proyecto; la que se describe aquí es el punto de partida cuando no hay ninguna.

## Modo local sin git

Si `GIT_REMOTE_URL` está vacía o vale `PENDIENTE` (o `GIT_MODE=local`), el skill entra en modo local: omite fetch, worktree, ramas, commit, PR y despliegues. Arquitectura, backlog, implementación, TDD, regresión y gates G0–G4 se ejecutan igual. La entrega se registra en `docs/sprints/sprint-N/cambios-locales.md`, G5 y G6 quedan pendientes, y la conversión a remoto está en `references/03-sprint.md`.

## Proyectos existentes o avanzados

No crees estructura nueva sobre convenciones existentes. Antes de cualquier componente, ejecuta el **Paso -1** de `.claude/skills/software-factory/references/01-architecture.md`: lee sin modificar (git, ramas, `.env`, estructura, backlog, pruebas, CI/CD), escribe `docs/fabrica/adaptacion.md` con la plantilla `assets/adaptacion-template.md` y espera aprobación. Mapea `GIT_QA_BRANCH` y `GIT_PROD_BRANCH` a las ramas reales, conserva IDs del backlog y crea una línea base de regresión antes de tocar código.

## Los tres componentes

Elige el punto de entrada según lo que pida el usuario. Si no existen las etapas previas, pregúntale qué hay ya; no las inventes en silencio.

### 1. Arquitectura

Cuando el usuario pida diseñar el proyecto, definir el stack, decidir entre monolito/microservicios, documentar decisiones o definir la infraestructura.

- Lee: `.claude/skills/software-factory/references/01-architecture.md`
- Plantilla: `.claude/skills/software-factory/assets/architecture-template.md`
- ADR: `.claude/skills/software-factory/assets/adr-template.md`
- Entrega: `docs/architecture/overview.md`, `docs/architecture/adr/*.md`
- Al crear el proyecto, genera `.env` y `.env.example` para el git externo desde `.claude/skills/software-factory/assets/env.example`, y asegura que `.gitignore` excluya `.env`. Nunca inventes remotos ni tokens: pregúntalos o márcanos `PENDIENTE`. Push de la rama del sprint y PR para aprobación (`GIT_AUTO_PUSH=true`, `GIT_PR_CREATE=true`), pero sin merge ni despliegue automáticos (`GIT_AUTO_MERGE=false`, `GIT_AUTO_DEPLOY=false`).
- Imprescindible: completar el **perfil de infraestructura**. Los campos no definidos se escriben como `NO DEFINIDO: requiere decisión del usuario`.

### 2. Backlog

Cuando el usuario pida crear historias, priorizar, estimar o mantener el backlog.

- Lee: `.claude/skills/software-factory/references/02-backlog.md`
- Plantilla: `.claude/skills/software-factory/assets/backlog-template.md`
- Entrega: `docs/backlog/backlog.md`
- Toda historia lleva criterios de aceptación verificables, puntos, prioridad y etiquetas `FE`/`BE`/`DB`/`SEC`/`QA`.
- Lee el backlog existente antes de escribir: actualiza, no reemplaces.
- El backlog no contiene tareas: el desglose por especialista se hace al planificar el sprint (componente 3).
- El sprint escribe de vuelta aquí los ajustes a las historias (planificación, ejecución y cierre), con rastro en el Historial de ajustes. Solo el orquestador edita este archivo durante el sprint.

### 3. Sprint y build

Cuando el usuario pida arrancar/ejecutar un sprint, hacer el build o construir una funcionalidad completa.

- Lee: `.claude/skills/software-factory/references/03-sprint.md`
- Lee: `.claude/skills/software-factory/references/orchestration.md`
- Plantilla: `.claude/skills/software-factory/assets/sprint-template.md`
- Entrega: `docs/sprints/sprint-N/{plan,progreso,entregable,retrospectiva}.md` + código, migraciones y pruebas.

## Orquestación con cinco especialistas

El sprint se ejecuta con un orquestador y cinco roles. Cada entorno tiene sus propios archivos de rol, todos derivados de `.claude/agents/*.md`:

- Claude Code: `.claude/agents/sf-*.md` (subagentes).
- Codex: `.codex/agents/sf-*.toml` (custom agents, `developer_instructions`).
- OpenCode: `.opencode/agents/sf-*.md` (`mode: subagent` / `all`).

En un harness sin subagentes, ejecuta los roles **secuencialmente** respetando el mismo orden de dependencias y los mismos gates. Cambia el paralelismo, no la calidad. DevOps interviene solo en la promoción, no en el build del sprint.

| Rol | Archivo | Dominio |
| --- | --- | --- |
| Orquestador | `.claude/agents/sf-orchestrator.md` | Plan, reparto, dependencias, gates, cierre |
| Frontend | `.claude/agents/sf-frontend.md` | UI, estado, accesibilidad, consumo de API |
| Backend | `.claude/agents/sf-backend.md` | Servicios, API, lógica, autenticación |
| DBA | `.claude/agents/sf-dba.md` | Schema, migraciones reversibles, índices |
| Security | `.claude/agents/sf-security.md` | Amenazas, OWASP, secretos, revisión |
| Test | `.claude/agents/sf-test.md` | Casos de prueba, cobertura, gates |
| DevOps | `.claude/agents/sf-devops.md` | QA/PROD, pipeline y PR de promoción |

Modelo de ramas: `desarrollo` (QA) es la base de los worktrees y destino de los PR del sprint; `produccion` (PROD) solo recibe el PR de promoción de DevOps. Nunca se commitea directamente en ninguna de las dos.

Orden de dependencias: contratos → DBA → Backend → Frontend → Test → gates → Done. Security y Test participan desde el diseño y cierran con sus gates.

Cada agente reporta con el formato definido en `references/orchestration.md`. Un `DONE` sin pruebas no es `DONE`.

## Entrega en Git al cerrar el sprint

Al iniciar el sprint, el orquestador hace `git fetch <remote> --prune` (nunca `pull`) y crea o reutiliza un worktree aislado en `GIT_WORKTREE_DIR/sprint-N` (por defecto `worktrees/`, dentro del proyecto e ignorado por Git) desde `<remote>/<GIT_QA_BRANCH>` (`desarrollo`). Comprueba antes que el checkout principal esté limpio. Todo el sprint —commit, push, PR y correcciones— ocurre dentro de ese worktree, que no se retira hasta la aprobación y el merge.

Tras G0–G4 y los reportes DONE, el orquestador commitea en `GIT_SPRINT_BRANCH` (`sprint/sprint-N`), hace push de esa rama y abre un PR contra `GIT_QA_BRANCH` (`desarrollo`) con la evidencia de los gates. Nunca commitea en `desarrollo` ni en `produccion`, nunca usa `git add -A`, nunca incluye `.env` ni secretos, y nunca mergea ni despliega. Si faltan remoto o credenciales, se detiene y pide la configuración.

El gate G5 lo cierra el **usuario final**: revisa y aprueba el PR a `desarrollo`; el merge y el despliegue de **QA** ocurren después, a cargo del usuario o del CI, nunca del orquestador.

El gate **G6** (promoción a PROD) lo cierra **DevOps**: prepara el PR de `desarrollo` a `produccion`, pero requiere **aprobación humana explícita**; ni DevOps ni el orquestador mergean ni despliegan (`GIT_PROMOTE_TO_PROD=false`, `GIT_AUTO_MERGE=false`). Solo tras esa aprobación el CI despliega PROD. Si la promoción es rechazada (Fase G), G6 sigue abierto, `produccion` queda intacta y el reintento exige PR nuevo y aprobación nueva.

Si el PR es rechazado, se ejecuta la Fase E: convertir el feedback en cambios concretos, reabrir historias, registrar el rastro en backlog/progreso/retrospectiva, repetir los gates afectados y actualizar el PR existente desde la misma rama. Nunca se salta un gate con un commit correctivo.

## Scripts y CI/CD

- `python <ruta-relativa-al-skill>/scripts/install.py --target .` instala el skill en el proyecto actual (rutas relativas; no sobrescribe).
- `python .claude/skills/software-factory/scripts/bootstrap.py --root .` crea la estructura y el `.env` sin sobrescribir archivos existentes.
- `python .claude/skills/software-factory/scripts/check_gates.py --root RUTA --sprint N` comprueba la estructura de los artefactos (no la verdad de la evidencia).
- `python .claude/skills/software-factory/scripts/pr_body.py --root RUTA --sprint N` genera `pr.md` desde el plan y el entregable.
- El despliegue lo hace el pipeline tras aprobación y merge, no el orquestador: `references/05-cicd.md` y plantilla `assets/ci-workflow.yml`.

## Estándares de calidad no negociables

- **Frontend y Backend: TDD por defecto.** Test primero (rojo), implementación mínima (verde), refactor. Sin evidencia rojo → verde no hay DONE.
- **Test: línea base y regresión.** Antes de repartir la primera tarea ejecuta la suite sobre la rama base y escribe `docs/sprints/sprint-N/baseline.md`. Si sale ROJA, el sprint no arranca. Después corre la regresión completa en cada integración y antes de G3, comparando contra esa línea base. Nunca desactiva, omite ni salta pruebas para que pasen.
- **Security: OWASP.** Top 10 vigente (declara la versión), Cheat Sheet Series y ASVS si aplica. Entrega controles concretos a FE/BE antes de implementar y presenta tabla categoría → control → evidencia en G2.

## Gates que no se pueden saltar

| Gate | Criterio |
| --- | --- |
| G0 Contratos | OpenAPI y schema de DB acordados y escritos antes de paralelizar |
| G1 Implementación | FE/BE con evidencia TDD rojo → verde; DB con migración reversible |
| G2 Seguridad | Tabla OWASP con versión y evidencia + cero findings altos/críticos o riesgo aceptado por escrito |
| G3 Calidad | Pruebas nuevas y regresión completa en verde, sin pruebas desactivadas, cobertura acordada |
| G4 Entrega | DoD por historia y documentación del sprint completa |

La infraestructura manda: las opciones de ejecución (proceso único, Docker Compose, Kubernetes, serverless) se toman del perfil de arquitectura. Si dice NO DEFINIDO, detente y pregunta.

## Idioma

Escribe en el idioma del usuario. Mantén identificadores de código en el estilo que ya use el repositorio.
