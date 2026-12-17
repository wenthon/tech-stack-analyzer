---
name: tech-stack-analyzer
description: >-
  Analyze a project's source code, dependency manifests, lockfiles, and configuration files to produce a complete, version-pinned tech stack inventory (技术栈.md) and compact AI development guardrails (AGENTS.md) in the project root. Use whenever asked to analyze or document a codebase's tech stack (Java/Spring/MyBatis-Plus/MQ/Redis/DB, Frontend/Vue/React/TypeScript/Vite/Element Plus/ESLint/uni-app/Node/custom components, Python/Go/Docker), audit dependency versions, or generate 技术栈.md and AGENTS.md as development specifications.
---

# Tech Stack Analyzer

Inspect a repository's manifests, lockfiles, configuration files, and source modules to generate a **dual-layer specification** at the project root:

1. **`<project_root>/技术栈.md`** (Full Baseline Archive): Complete version-pinned tech stack inventory, transitive BOM/lockfile versions, negative inventory, encapsulated modules, infra/CI/K8s details, and unpinned risks.
2. **`<project_root>/AGENTS.md`** (Compact AI Guardrails, ~80–120 lines): High-signal rules tailored for AI coding tools' auto-loaded context — exact pitfall-prone versions, negative inventory, real architecture layering, reusable module index, forbidden redlines, and real build/verify commands, with a pointer to `技术栈.md`.

If the user explicitly requests only one of the two files, generate only the requested file.

## Core Rules

1. **Zero Fabrication**: State only versions and technologies directly observed in project files. Distinguish clearly between:
   - **Locked/Resolved Version** (from lockfiles, parent POM/BOM, or explicit version pins)
   - **Declared Version / Range** (from `package.json` semver ranges or property placeholders)
   - **Driver / Client Only** (e.g., JDBC driver version is known, but external DB server version is not pinned in the repo -> label as `未显式锁定（驱动版本 x.y.z）` unless found in `docker-compose*.yml` or SQL/config)
2. **Negative Inventory (Anti-Hallucination)**: Explicitly record common conventions that are **absent** (e.g., no frontend engineering, no Swagger/Knife4j, no `@TableLogic`/`MetaObjectHandler`, custom Undertow filter gateway instead of Spring Cloud Gateway) so future AI edits do not hallucinate them.
3. **Safe Merge for `AGENTS.md`**: If `<project_root>/AGENTS.md` already exists, read it first and preserve valid team conventions while updating exact versions, negative inventory, and the `技术栈.md` pointer.
4. **Avoid Cross-Doc Drift**: Keep full dependency tables and infra details in `技术栈.md`; keep `AGENTS.md` lean and actionable.
5. **Secret Hygiene**: Never copy passwords, tokens, API keys, or credentials from config files into either output file.

## Execution Workflow

### Step 1: Collect Raw Inventory

Run the stdlib-only scanner script relative to this skill's directory if Python 3 is available:

```bash
python scripts/scan_stack.py "<project_root>"
```

If Python is unavailable, or if a module is missed, inspect the repository layout, manifests, lockfiles, and config files directly.

### Step 2: Deep Inspection by Stack

Load only the reference guides relevant to the detected project stacks:

- **Java / JVM / Spring projects**: Read [references/java-jvm.md](references/java-jvm.md). When `pom.xml` relies on an external/private parent POM or BOM (e.g. company starter), check `~/.m2/repository/` if locally cached to resolve exact transitive versions.
- **Frontend / Node.js / uni-app / Cross-platform projects**: Read [references/frontend-node.md](references/frontend-node.md).
- **Python, Go, Rust, Docker/Compose, CI/CD, and DB migrations**: Read [references/other-and-infra.md](references/other-and-infra.md).

For multi-module repositories (Maven multi-module, Gradle subprojects, pnpm/npm workspaces, or frontend+backend monorepos), inspect both root configs and each sub-application/module.

### Step 3: Inspect Encapsulated Project Components & Conventions

Inspect the source directories and existing docs (`README.md`, `AGENTS.md`, `src/components/`, `src/composables/`, `src/hooks/`, `src/utils/`, `src/api/`, `src/stores/`, `src/router/`, `common/`, `framework/`, `core/`) to record:

- Self-encapsulated UI/business components, wrappers, and reusable utilities (exact paths & package names)
- Backend unified response/pagination wrappers, exception/error-code体系, distributed lock/cache wrappers, layering (`Api`/`Client`/`Biz`/`Service`/`Mapper` or equivalent)
- Frontend request interceptors, permission guards, global components, and coding style (`<script setup lang="ts">`, etc.)
- Database DDL conventions and real build/lint/test/CI commands

### Step 4: Generate `技术栈.md` and `AGENTS.md`

1. Read [references/output-template.md](references/output-template.md) and write `<project_root>/技术栈.md`.
2. Read [references/agents-template.md](references/agents-template.md) and write (or merge) `<project_root>/AGENTS.md`.

### Step 5: Verify Deliverables

Before finishing, verify both `<project_root>/技术栈.md` and `<project_root>/AGENTS.md`:
- Exist at the project root with exact filenames `技术栈.md` and `AGENTS.md`
- Contain no template placeholders (`TODO`, `TBD`, `<version>`, unadapted boilerplate) or leaked secrets
- Cite real file paths and observed versions, including pitfall-prone versions and negative inventory
- `AGENTS.md` stays compact (~80–120 lines) and links to `技术栈.md` for full dependency details
