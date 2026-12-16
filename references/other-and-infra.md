# Other Stacks, Databases & Infrastructure Guide

Use this checklist when the repository includes containers, CI/CD, database migrations, or non-Java/JS services.

## 1. Containers, Middleware & Infrastructure

- **Dockerfiles**: Check `FROM` base images and tags (often the most reliable source for exact JDK, Node, Python, Go, or Nginx versions).
- **Docker Compose** (`docker-compose*.yml` / `compose*.yml`): List all `services` and their `image:` tags (e.g., `mysql:8.0.36`, `redis:7.2-alpine`, `rabbitmq:3.13-management`, `apache/rocketmq:5.1.4`, `confluentinc/cp-kafka:*`, `nacos/nacos-server:*`, `nginx:*`, `minio/minio:*`, `elasticsearch:*`).
- **Reverse Proxy / Gateway**: Check `nginx.conf` / `default.conf` / `apisix` / `traefik` configs.
- **CI/CD**: Check `.github/workflows/*.yml`, `.gitlab-ci.yml`, `Jenkinsfile` for runtime versions (`actions/setup-java`, `actions/setup-node`), build commands, and test/lint gates.

## 2. Database Schemas & Migrations

- Check `src/main/resources/db/migration/` (Flyway), `liquibase/`, `sql/`, `prisma/schema.prisma`, `drizzle.config.*`, `alembic/` to identify target database dialects, versioned schema tooling, and SQL conventions.

## 3. Additional Languages (If Present)

- **Python**: `pyproject.toml`, `requirements*.txt`, `uv.lock`, `poetry.lock`, `.python-version` -> Python version, web framework (`fastapi`, `django`, `flask`), ORM (`sqlalchemy`, `tortoise-orm`, `django`), task queue (`celery`, `arq`), validation (`pydantic`), linter/formatter (`ruff`, `mypy`, `pytest`).
- **Go**: `go.mod`, `go.sum` -> Go version, web framework (`gin`, `echo`, `fiber`, `chi`), ORM (`gorm`, `ent`, `sqlx`), Redis/MQ clients (`go-redis`, `sarama`, `franz-go`).
- **Rust**: `Cargo.toml`, `Cargo.lock` -> Edition/MSRV, framework (`axum`, `actix-web`), runtime (`tokio`), ORM (`sqlx`, `sea-orm`, `diesel`).
- **.NET / C#**: `*.csproj`, `Directory.Build.props`, `global.json` -> TargetFramework (`net8.0`, etc.), ASP.NET Core, Entity Framework Core, NuGet packages.
- **Flutter / Dart**: `pubspec.yaml`, `pubspec.lock` -> Dart/Flutter SDK constraints, state management (`riverpod`, `bloc`, `get`), networking (`dio`).
