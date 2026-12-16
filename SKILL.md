---
name: tech-stack-analyzer
description: >-
  Analyze a project's source code, dependency manifests, lockfiles, and configuration files to produce a complete, version-pinned tech stack inventory and development specification at 技术栈.md in the project root. Use whenever asked to analyze or document a codebase's tech stack (Java/Spring/MyBatis-Plus/MQ/Redis/DB, Frontend/Vue/React/TypeScript/Vite/Element Plus/ESLint/uni-app/Node/custom components, Python/Go/Docker), audit dependency versions, or generate 技术栈.md as a technical specification for subsequent development.
---

# Tech Stack Analyzer

Inspect a repository's manifests, lockfiles, configuration files, and source modules to produce an accurate, version-pinned inventory and subsequent-development technical specification at `<project_root>/技术栈.md`.

## Core Rules

1. **Zero Fabrication**: State only versions and technologies directly observed in project files. Distinguish clearly between:
   - **Locked/Resolved Version** (from lockfiles or explicit version pins)
   - **Declared Version / Range** (from `package.json` semver ranges, parent/BOM-managed Maven deps)
   - **Driver / Client Only** (e.g., JDBC driver version is known, but external DB server version is not pinned in the repo -> label as `未显式锁定（驱动版本 x.y.z）` unless found in `docker-compose*.yml` or SQL/config)
2. **Cover All Layers**: Capture runtimes, core frameworks, build tools, UI/component libraries, ORM/DB, cache, message queues, code quality tools, infrastructure/Docker, AND **project-encapsulated components/utilities**.
3. **Output Location**: Always write the final inventory to `技术栈.md` at the current project root directory.
4. **Secret Hygiene**: Never copy passwords, tokens, API keys, or credentials from config files into `技术栈.md`.

## Execution Workflow

### Step 1: Collect Raw Inventory

Run the stdlib-only scanner script relative to this skill's directory if Python 3 is available:

```bash
python scripts/scan_stack.py "<project_root>"
```

If Python is unavailable, or if a module is missed, inspect the repository layout, manifests, lockfiles, and config files directly.

### Step 2: Deep Inspection by Stack

Load only the reference guides relevant to the detected project stacks:

- **Java / JVM / Spring projects**: Read [references/java-jvm.md](references/java-jvm.md).
- **Frontend / Node.js / uni-app / Cross-platform projects**: Read [references/frontend-node.md](references/frontend-node.md).
- **Python, Go, Rust, Docker/Compose, CI/CD, and DB migrations**: Read [references/other-and-infra.md](references/other-and-infra.md).

For multi-module repositories (Maven multi-module, Gradle subprojects, pnpm/npm workspaces, or frontend+backend monorepos), inspect both root configs and each sub-application/module so no sub-project's stack is omitted.

### Step 3: Inspect Encapsulated Project Components & Conventions

Do not stop at third-party packages. Inspect the actual source directories identified during scanning (such as `src/components/`, `src/composables/`, `src/hooks/`, `src/utils/`, `src/api/`, `src/stores/`, `src/router/`, `common/`, `framework/`, `core/`) to record:

- Self-encapsulated UI/business components and their responsibilities
- HTTP request/response wrappers, auth/permission guards, router/interceptor setup
- Backend unified response wrappers, global exception handlers, base entities, and custom annotations/starters
- Actual coding patterns used in entry files (e.g., Vue `<script setup lang="ts">` vs Options API, Spring Boot 3 `jakarta.*` vs Spring Boot 2 `javax.*`)

### Step 4: Generate `技术栈.md`

Follow the structure and checklist in [references/output-template.md](references/output-template.md) to write `<project_root>/技术栈.md`.

Ensure the document includes both:
1. **Complete Versioned Inventory** (tables with exact declared/locked versions and source file paths)
2. **Subsequent Development Technical Specifications (`后续开发技术规范要求`)** derived from the actual stack, tooling scripts, architectural patterns, and encapsulated modules so future development and AI assistants strictly conform to the project.

### Step 5: Verify Deliverable

Before finishing, verify `<project_root>/技术栈.md`:
- Exists at the project root with filename `技术栈.md`
- Contains no template placeholders (`TODO`, `TBD`, `<version>`) or leaked secrets
- Accurately cites real file paths and observed versions for every listed item
- Clearly lists any unpinned external service versions under `待确认/未显式锁定项`
