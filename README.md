# Software Factory — guía de uso

Este repositorio contiene un skill que convierte una idea en software entregable siguiendo tres etapas: **arquitectura → backlog → sprint**. Funciona en Claude Code, Codex y OpenCode.

```
Idea / requisitos
      │
      ▼
 [1] ARQUITECTURA ──► docs/architecture/     (ADRs, vistas, infraestructura)
      │
      ▼
 [2] BACKLOG ───────► docs/backlog/          (épicas, historias, DoR/DoD)
      │
      ▼
 [3] SPRINT + BUILD ► docs/sprints/sprint-N/ (plan, tareas, código, evidencia)
```

La regla central: **todo se escribe en disco**. La conversación se olvida; los archivos no.

---

## 1. Inicio rápido

Abre tu agente en esta carpeta y pega uno de estos prompts:

| Quieres... | Prompt |
| --- | --- |
| Diseñar el proyecto | `Usa el skill software-factory. Diseña la arquitectura de un gestor de tareas con autenticación. Necesito ADRs y el perfil de infraestructura.` |
| Crear el backlog | `Usa el skill software-factory. Crea el backlog a partir de la arquitectura: épicas, historias con criterios de aceptación, priorización MoSCoW y estimación.` |
| Ejecutar un sprint | `Usa el skill software-factory. Configura y ejecuta el sprint 1 con el orquestador y los cinco especialistas.` |
| Todo junto | `Usa el skill software-factory. Quiero construir un gestor de tareas: empieza por la arquitectura, sigue con el backlog y ejecuta el primer sprint.` |

Si no dices qué etapa quieres, el skill pregunta qué existe ya en vez de inventárselo.

---

Si el proyecto **ya está avanzado**, no lo trates como nuevo. Dile al modelo:

```text
El proyecto ya existe. Antes de crear nada, ejecuta el Paso -1 del skill:
lee lo que hay, escribe docs/fabrica/adaptacion.md y espera mi aprobación.
```

El informe usa `assets/adaptacion-template.md` y decide qué se respeta, qué se adapta y qué se crea. Las ramas reales del proyecto se mapean en `GIT_QA_BRANCH` y `GIT_PROD_BRANCH`; el backlog existente conserva sus IDs; y se crea una línea base de regresión antes de modificar código.

## 2. Cómo invocarlo en cada entorno

El skill se llama `software-factory`. Su descripción incluye palabras de activación como *fábrica de software*, *diseñar arquitectura*, *crear backlog*, *arrancar sprint*, *hacer el build*, así que normalmente se activa solo.

| Entorno | Invocación explícita | Cómo se descubre |
| --- | --- | --- |
| **Claude Code** | Escribe `usa el skill software-factory para ...` | `.claude/skills/software-factory/` |
| **Codex** | `$software-factory` (o `/skills` para ver la lista) | `.agents/skills/software-factory/` → junction a la carpeta anterior |
| **OpenCode** | `@software-factory` en el prompt, o se activa solo | `.claude/skills/` es fuente compatible |

Los siete roles (orquestador, cinco especialistas de construcción e ingeniero DevOps) están definidos tres veces, una por entorno, pero la definición canónica es `.claude/agents/sf-*.md`:

- Claude Code → `.claude/agents/sf-*.md`
- Codex → `.codex/agents/sf-*.toml` (`developer_instructions`)
- OpenCode → `.opencode/agents/sf-*.md` (`mode: subagent`)

`AGENTS.md` (Codex/OpenCode) y `opencode.jsonc` (profundidad de subagentes) se cargan automáticamente; no hay que configurar nada.

> En Windows, `.agents/skills/software-factory` es un *junction* hacia `.claude/skills/software-factory` para no duplicar contenido. Si migras a Linux/macOS, sustitúyelo por un symlink o una copia.

---

## 3. Los tres componentes

### Componente 1 — Arquitectura

**Entrada:** objetivos de negocio, requisitos, restricciones e infraestructura disponible.

**Qué hace:** levanta contexto, define el estilo arquitectónico, documenta cuatro vistas (lógica, datos, integración, despliegue), escribe ADRs y completa el **perfil de infraestructura**.

**Salida:**
```
docs/architecture/
├── overview.md
└── adr/
    ├── 001-estilo-arquitectonico.md
    ├── 002-base-de-datos.md
    ├── 003-autenticacion.md
    └── 004-despliegue.md
```

**Punto clave:** los campos que no se conocen se escriben como `NO DEFINIDO: requiere decisión del usuario`. El agente pregunta en vez de asumir. Ese perfil manda después en el sprint.

**Al crear el proyecto** se generan además `.env` (local, no versionado) y `.env.example` (plantilla versionable) desde `assets/env.example`, y se asegura que `.gitignore` excluya `.env`. Incluyen `GIT_PROVIDER`, `GIT_REMOTE_URL`, `GIT_DEFAULT_BRANCH`, `GIT_QA_BRANCH` (`desarrollo`), `GIT_PROD_BRANCH` (`produccion`), `GIT_SPRINT_BRANCH`, `GIT_WORKTREE_DIR`, `GIT_FETCH_BEFORE_SPRINT`, identidad para commits, `GIT_TOKEN` (vacío: se inyecta por entorno o CI) y los flags de entrega: `GIT_AUTO_PUSH=true`, `GIT_PR_CREATE=true`, `GIT_AUTO_MERGE=false`, `GIT_AUTO_DEPLOY=false`, `GIT_PROMOTE_TO_PROD=false`. Lo que no proporciones queda marcado como `PENDIENTE`; nunca se inventa un remoto ni un token. Security revisa esto en el gate G2.

**Detalle:** `.claude/skills/software-factory/references/01-architecture.md`

### Componente 2 — Backlog

**Entrada:** la arquitectura y los objetivos de negocio.

**Qué hace:** divide en épicas, escribe historias *Como / quiero / para*, añade criterios de aceptación verificables (Given/When/Then), prioriza (MoSCoW, RICE o WSJF), estima en puntos Fibonacci y define Ready/Done.

**Salida:** `docs/backlog/backlog.md`

**Punto clave:** el backlog **no contiene tareas**. Solo historias. Las etiquetas `FE`/`BE`/`DB`/`SEC`/`QA` indican qué disciplinas intervienen, para dimensionar capacidad. El desglose se hace en el sprint, y el sprint **escribe de vuelta** aquí cualquier ajuste a las historias (planificación, ejecución y cierre), con rastro en el Historial de ajustes.

**Detalle:** `.claude/skills/software-factory/references/02-backlog.md`

### Componente 3 — Sprint y build

**Entrada:** historias Ready del backlog.

**Qué hace:** fija el sprint goal, calcula capacidad, selecciona historias, **desglosa cada historia en tareas**, acuerda contratos (OpenAPI + schema), reparte entre los cinco especialistas, integra, aplica gates y escribe la evidencia.

**Salida:**
```
docs/sprints/sprint-N/
├── baseline.md        ← regresión verde antes de empezar
├── cambios-locales.md ← entrega en modo local (sin git)
├── plan.md            ← histórico, tareas y contratos
├── progreso.md        ← seguimiento por ID de tarea
├── entregable.md      ← qué se construyó + evidencia
└── retrospectiva.md   ← qué ajustar
```

**Punto clave:** la infraestructura del componente 1 decide cómo se ejecuta (proceso único, Docker Compose, Kubernetes, serverless). Si al planificar o ejecutar aparece un problema en una historia, el orquestador la corrige en el backlog y lo registra en su Historial de ajustes; no se queda solo en el sprint.

**Detalle:** `.claude/skills/software-factory/references/03-sprint.md` y `references/orchestration.md`

---

## 4. El equipo: orquestador, especialistas y DevOps

El orquestador posee el plan; los especialistas son autónomos dentro de su dominio.

| Agente | ID | Responsabilidad |
| --- | --- | --- |
| Orquestador | `sf-orchestrator` | Reparte, sincroniza, resuelve conflictos, aplica gates, cierra |
| Frontend | `sf-frontend` | UI, estado, accesibilidad, consumo del OpenAPI |
| Backend | `sf-backend` | Servicios, API, lógica, autenticación, errores |
| DBA | `sf-dba` | Schema, migraciones reversibles, índices, semillas |
| Security | `sf-security` | Threat model, OWASP, secretos, dependencias |
| Test | `sf-test` | Casos desde criterios, cobertura, gates de calidad |
| DevOps | `sf-devops` | Entornos QA/PROD, pipeline y PR de promoción |

**Modelo de ramas y entornos:** `desarrollo` es la base de los worktrees y el destino de los PR del sprint; su merge despliega **QA** (G5, aprobado por el usuario). `produccion` solo recibe el PR de promoción de DevOps; su merge despliega **PROD** (G6, **aprobación humana obligatoria**). Nadie commitea directamente en esas dos ramas.

**Estándares no negociables:**

- **Frontend y Backend usan TDD por defecto**: test rojo → código verde → refactor. Ningún comportamiento se implementa sin un test previo, y el reporte debe incluir la evidencia de ambos estados.
- **Test fija la línea base y corre la regresión**: antes de empezar ejecuta la suite sobre la rama base y escribe `baseline.md`; si sale ROJA, el sprint no arranca. Después corre todas las pruebas existentes en cada integración y antes de G3, comparando contra esa base. Nunca desactiva ni salta pruebas para que pasen.
- **Security sigue OWASP**: Top 10 vigente (declara la versión), Cheat Sheet Series y ASVS si aplica. Entrega controles concretos a FE/BE antes de implementar y presenta tabla categoría → control → evidencia en G2.

**Orden de dependencias:**

```
Contratos ──► DBA ──► Backend ──► Frontend ──► Test ──► Gates ──► Done
                 └── Security y Test transversales
```

- Paralelizables desde el inicio: DBA con el threat model y el diseño de pruebas.
- Solo tras el OpenAPI: Frontend y Backend en paralelo.
- Un `DONE` sin pruebas se devuelve al agente.

Cada especialista reporta con un formato fijo (estado, archivos, decisiones, contratos, cambios en datos, pruebas, riesgos, bloqueos). Ese formato es lo que permite al orquestador detectar contradicciones. Ver `references/orchestration.md`.

---

## 5. Gates que no se saltan

| Gate | Momento | Criterio |
| --- | --- | --- |
| **G0** Contratos | Antes de paralelizar | OpenAPI y schema de DB escritos y acordados |
| **G1** Implementación | Antes de integrar | FE/BE con evidencia TDD rojo → verde; DB con migración reversible |
| **G2** Seguridad | Antes de Done | Tabla OWASP con versión y evidencia + cero findings altos/críticos o riesgo aceptado por escrito |
| **G3** Calidad | Antes de Done | Pruebas nuevas y regresión completa en verde, sin pruebas desactivadas, cobertura acordada |
| **G4** Entrega | Cierre | DoD por historia + documentación del sprint completa |
| **G5** QA | Tras aprobación del PR a `desarrollo` | Checks en verde + merge en `desarrollo` + despliegue de QA |
| **G6** PROD | Promoción | PR `desarrollo` → `produccion` con **aprobación humana** + evidencia de QA + despliegue de PROD |

G0–G4 los aplica el orquestador; G5 lo cierra el usuario; G6 lo cierra DevOps con aprobación humana. Si un gate falla, el sprint no avanza. El orquestador reporta el estado real, nunca un "casi".

### Entrega en Git y aprobación

Al **iniciar** el sprint, el orquestador hace `git fetch <remote> --prune` (nunca `pull`, para no mezclar en la rama actual), verifica que el checkout principal esté limpio y crea o reutiliza un worktree en `GIT_WORKTREE_DIR/sprint-N` (por defecto `worktrees/`, dentro del proyecto e ignorado por Git) partiendo de `<remote>/<GIT_QA_BRANCH>` (`desarrollo`). Todo el trabajo del sprint ocurre dentro de ese worktree y no se retira hasta que el PR sea aprobado y mergeado.

Al superar G0–G4, el orquestador entra en **Fase D**: commitea en `GIT_SPRINT_BRANCH` (`sprint/sprint-N`), hace push solo de esa rama y abre un PR contra `GIT_QA_BRANCH` (`desarrollo`) con la evidencia de los gates. Nunca commitea en `desarrollo` ni en `produccion`, nunca usa `git add -A`, nunca incluye `.env` ni secretos, y **nunca mergea ni despliega**. Si faltan remoto o credenciales, se detiene y pide la configuración.

El **gate G5** lo cierra el usuario final: revisa y aprueba el PR a `desarrollo`. El merge y el despliegue de **QA** ocurren después, a cargo del usuario o del CI. El orquestador entrega la URL del PR y termina su turno.

El **gate G6** lo cierra DevOps: prepara el PR de `desarrollo` a `produccion`, pero exige **aprobación humana explícita**; ni DevOps ni el orquestador mergean ni despliegan. Solo tras esa aprobación el CI despliega **PROD**. Si la promoción se rechaza (Fase G), G6 sigue abierto, `produccion` queda intacta y el reintento exige un PR nuevo con aprobación nueva.

Si el PR es **rechazado**, se ejecuta la Fase E: el feedback se convierte en cambios concretos, se reabren las historias afectadas, se registra el rastro en backlog/progreso/retrospectiva y se repiten los gates afectados antes de actualizar el mismo PR. Nunca se salta un gate con un commit correctivo.

---

## 6. Ejemplo de extremo a extremo

**1. Arquitectura.** El agente pregunta por infraestructura. Respondes: *"un solo servidor Linux con PostgreSQL, sin Docker todavía, sin CI"*. Escribe `overview.md` con ese perfil y cuatro ADRs.

**2. Backlog.** Le dices: *"quiero que los usuarios se registren y creen tareas"*. Genera:

```markdown
### US-001 — Registro de usuario con correo y contraseña
**Épica:** EP-001 Gestión de identidad · **Prioridad:** Must
**Puntos:** 5 · **Estado:** Ready · **Etiquetas:** FE, BE, DB, SEC, QA

**Como** visitante quiero crear una cuenta con correo y contraseña para acceder a mis tareas.

**Criterios de aceptación**
- [ ] Dado un correo nuevo y contraseña válida, cuando envío el formulario,
      entonces recibo 201 con mi ID.
- [ ] Dado un correo duplicado, entonces recibo 409 sin crear otro registro.
- [ ] La contraseña se guarda con bcrypt y nunca aparece en logs ni respuestas.
- [ ] El formulario es navegable por teclado y sus campos están etiquetados.

**Dependencias:** ADR-003 (autenticación)
```

**3. Sprint.** El orquestador desglosa y reparte:

```markdown
| ID tarea | Historia | Disciplina | Descripción | Estimación |
| --- | --- | --- | --- | --- |
| US-001-DB-1 | US-001 | DB | Migración `001_create_users` reversible | 1 h |
| US-001-BE-1 | US-001 | BE | `POST /users` con validación y hash | 3 h |
| US-001-FE-1 | US-001 | FE | Formulario con estados carga/error | 3 h |
| US-001-SEC-1 | US-001 | SEC | Threat model + rate limit + logs sin PII | 1 h |
| US-001-QA-1 | US-001 | QA | Integración + e2e del formulario | 2 h |
```

Luego lanza a los cinco especialistas, aplica G0–G4 y escribe `entregable.md`.

---

## 7. Personalización

| Quieres cambiar... | Edita |
| --- | --- |
| Cuándo se activa el skill | El campo `description` en `.claude/skills/software-factory/SKILL.md` |
| El flujo de los tres componentes | `SKILL.md` y `references/0*.md` |
| Plantillas de documentos | `assets/*.md` |
| Responsabilidades de un especialista | `.claude/agents/sf-*.md` (canónico) |
| Resumen del rol en Codex/OpenCode | `.codex/agents/*.toml` y `.opencode/agents/*.md` |
| Instrucciones globales del repo | `AGENTS.md` |

Después de tocar los agentes de Codex/OpenCode, propaga el resumen desde el archivo canónico: los tres juegos deben seguir diciendo lo mismo.

---

## 8. Preguntas frecuentes

**¿El skill se activa siempre?**
No. Se activa cuando el prompt encaja con su descripción. Puedes forzarlo mencionándolo (`usa el skill software-factory`, `$software-factory`, `@software-factory`).

**¿Puedo entrar directo al sprint sin arquitectura ni backlog?**
Sí, pero el orquestador te preguntará por la infraestructura y por las historias. Si no hay historias Ready, no puede planificar.

**¿Qué pasa si ya existe un backlog?**
Se lee primero y se actualiza: se conservan IDs, estimaciones e histórico. Nunca se reemplaza a ciegas.

**¿Y si el proyecto ya está avanzado?**
Se ejecuta el Paso -1 (descubrimiento). Se lee sin modificar, se escribe `docs/fabrica/adaptacion.md` y se espera tu aprobación antes de crear nada. Las ramas reales se mapean en las variables del skill, el backlog conserva sus IDs y se crea una línea base de regresión antes de tocar código.

**¿Y si no hay subagentes en mi harness?**
Ejecuta los cinco roles en secuencial, en el orden de dependencias, con los mismos gates. Cambia el paralelismo, no la calidad.

**¿Por qué el backlog no tiene tareas?**
Porque las tareas dependen del contrato y la infraestructura acordados en el sprint. Ponerlas en el backlog las deja obsoletas en cuanto cambia una decisión técnica.

**¿El sprint modifica las historias del backlog?**
Sí, cuando hace falta: en planificación (dividir una historia, aclarar un criterio, corregir dependencias) y en ejecución (un criterio resulta inviable o falta uno). Solo lo hace el orquestador, con una fila en el Historial de ajustes que indica fecha, HU, cambio, razón y origen. Los IDs existentes no se cambian y los cambios de alcance necesitan aprobación del usuario.

**¿Cómo sé que el sprint terminó de verdad?**
Porque existe `entregable.md` con evidencia y los cinco gates están marcados. Si no hay evidencia de TDD, regresión y OWASP, no está terminado.

**¿Quién escribe las pruebas si FE y BE hacen TDD y Test también?**
FE y BE escriben sus pruebas TDD (unitarias y de componente/endpoint) antes del código. Test deriva casos de los criterios de aceptación, escribe integración/e2e/contrato y ejecuta la regresión de todo el proyecto. No se duplican: TDD verifica comportamiento, Test verifica el sistema completo y lo que ya funcionaba.

**¿Qué versión de OWASP se usa?**
La vigente al iniciar el sprint; Security la declara en su reporte. Se complementa con OWASP Cheat Sheet Series para controles concretos y OWASP ASVS como checklist de verificación si el proyecto define un nivel.

**¿El agente hace push o crea PRs automáticamente?**
Sí, pero solo al cerrar el sprint y solo sobre la rama del sprint: hace el commit, el push y abre el PR para que lo apruebes. Nunca mergea ni despliega: `GIT_AUTO_MERGE=false` y `GIT_AUTO_DEPLOY=false` son salvaguardas fijas.

**¿Y si no configuro el git?**
Entra en **modo local**: no hay fetch, worktree, commit, PR ni despliegues. Arquitectura, backlog, código, TDD, regresión y gates G0–G4 funcionan igual. La entrega se escribe en `docs/sprints/sprint-N/cambios-locales.md` y G5/G6 quedan pendientes. Cuando configures el remoto, la conversión a modo remoto está descrita en `references/03-sprint.md`. Puedes forzarlo con `GIT_MODE=local` o dejar `GIT_MODE=auto` con `GIT_REMOTE_URL=PENDIENTE`.

**¿Quién despliega?**
El pipeline, en dos momentos: apruebas el PR a `desarrollo` → CI despliega QA; DevOps abre el PR de promoción a `produccion`, lo aprueba una persona → CI despliega PROD. El orquestador solo prepara el PR con la evidencia y te entrega la URL.

**¿La promoción a producción necesita aprobación humana?**
Sí, es obligatoria (G6). DevOps prepara el PR de `desarrollo` a `produccion`, pero ni él ni el orquestador pueden mergearlo ni desplegarlo: `GIT_PROMOTE_TO_PROD=false`, `GIT_AUTO_MERGE=false` y `GIT_AUTO_DEPLOY=false`. Sin aprobación explícita no hay despliegue en PROD.

---

## 9. Scripts y CI/CD

El skill incluye utilidades deterministas para reducir el trabajo manual. **Todas usan rutas relativas**: el origen se deriva de la ubicación del script y el destino es el directorio actual (o `--target` relativo).

Para instalarlo en un proyecto nuevo, coloca esta carpeta como hermana del proyecto y ejecuta desde el proyecto nuevo:

```sh
python "../software factory/.claude/skills/software-factory/scripts/install.py" --target . --sprint 1
```

El instalador copia `.claude/`, `.codex/agents/`, `.opencode/agents/`, `opencode.jsonc`, `AGENTS.md` y `README.md` sin sobrescribir, crea el enlace de Codex y ejecuta el bootstrap. Pásale los flags `--git-*` si quieres rellenar el `.env` ya con los datos del remoto.

Dentro de un proyecto ya instalado:

```sh
python .claude/skills/software-factory/scripts/bootstrap.py --root . --sprint 1
python .claude/skills/software-factory/scripts/check_gates.py --root . --sprint 1
python .claude/skills/software-factory/scripts/pr_body.py --root . --sprint 1
```

- `bootstrap.py` crea carpetas, copia plantillas y genera `.env` y `.env.example` **sin sobrescribir** lo que ya exista.
- `check_gates.py` verifica que los artefactos y secciones estén presentes. **No valida que la evidencia sea verdadera**: eso lo hace el orquestador con los reportes.
- `pr_body.py` genera `docs/sprints/sprint-N/pr.md` desde el plan y el entregable.

El despliegue lo ejecuta el pipeline, nunca el orquestador: tras la aprobación del PR y el merge en `desarrollo` despliega QA, y tras el PR de promoción aprobado y el merge en `produccion` despliega PROD. En ambos casos corre build, pruebas, regresión, seguridad y migraciones según el perfil de infraestructura, y escribe la evidencia. Detalle en `references/05-cicd.md` y plantilla en `assets/ci-workflow.yml`.

## 10. Estructura completa

```
.
├── README.md                          ← esta guía
├── AGENTS.md                          ← instrucciones para Codex/OpenCode
├── opencode.jsonc                     ← profundidad de subagentes
├── .claude/
│   ├── skills/software-factory/
│   │   ├── SKILL.md                   ← entrada del skill
│   │   ├── references/                ← 3 componentes + orquestación + CI/CD
│   │   ├── assets/                    ← plantillas (env.example, ci-workflow.yml...)
│   │   └── scripts/                   ← bootstrap, check_gates, pr_body
│   └── agents/sf-*.md                 ← definición canónica de los 6 roles
├── .codex/agents/sf-*.toml            ← mismos roles para Codex
├── .opencode/agents/sf-*.md           ← mismos roles para OpenCode
└── .agents/skills/software-factory    ← junction al skill (Codex)

.env                                   ← local, NO versionar (git externo)
.env.example                           ← plantilla sin secretos
.gitignore                             ← excluye .env

docs/                                  ← se genera al usar el skill
├── fabrica/
│   └── adaptacion.md                  ← solo proyectos existentes (Paso -1)
├── architecture/
├── backlog/
└── sprints/sprint-N/
```

## 11. Controles deterministas (v1.1)

Consulta [la guía del runner independiente](docs/factory-v1.1.md). El runner ejecuta políticas G0–G4 aprobadas, registra evidencia vinculada al commit y falla ante errores. No sustituye los scripts originales ni la aprobación humana G5/G6.
