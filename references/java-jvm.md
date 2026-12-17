# Java / JVM Tech Stack Inspection Guide

Use this checklist when `pom.xml`, `build.gradle`, `build.gradle.kts`, or `.java` / `.kt` files are present.

## 1. Runtime & Build System

- **JDK Version**: Check `pom.xml` (`<properties><java.version>`, `<maven.compiler.source/target/release>`), `build.gradle*` (`sourceCompatibility`, `targetCompatibility`, `JavaLanguageVersion.of(...)`, `jvmToolchain(...)`), `.java-version`, `.sdkmanrc`, and `Dockerfile` (`FROM eclipse-temurin:...` / `openjdk:...`).
- **Build Tool & Wrapper**: `pom.xml` + `.mvn/wrapper/maven-wrapper.properties`, `build.gradle*` + `gradle/wrapper/gradle-wrapper.properties` (`distributionUrl`), `gradle/libs.versions.toml`.

## 2. Core Frameworks & Ecosystem

Resolve `${property}` placeholders against `<properties>` and `<parent>` before reporting versions. If a dependency omits `<version>`, note that it is **managed by `<parent>` or BOM** (e.g., `managed by spring-boot-starter-parent 3.2.5`).

> **Resolving Private / External Parent POMs & BOMs**: When `pom.xml` inherits from a company/external parent or imports a BOM whose properties are not defined in the repo, check the local Maven cache (`~/.m2/repository/<groupPath>/<artifactId>/<version>/*.pom`) if accessible, so critical transitive versions (Spring Boot, MyBatis-Plus, JDBC driver, Redisson, Shiro, Jackson, etc.) are pinned accurately rather than left unknown.

- **Application Frameworks**:
  - `spring-boot-starter-parent` / `spring-boot-dependencies` / `spring-boot-starter-web` / `spring-boot-starter-webflux`
  - `spring-cloud-dependencies` / `spring-cloud-starter-*` (Gateway, OpenFeign, LoadBalancer, Stream)
  - `spring-cloud-alibaba-dependencies` (Nacos, Sentinel, Seata, RocketMQ)
  - Others: `dubbo-spring-boot-starter`, `quarkus-bom`, `micronaut-parent`, `solon-parent`
- **ORM & Data Access Middleware**:
  - `mybatis-plus-boot-starter` / `mybatis-plus-spring-boot3-starter` / `mybatis-plus`
  - `mybatis-spring-boot-starter` / `mybatis`
  - `mybatis-flex-spring-boot-starter`
  - `spring-boot-starter-data-jpa` / `hibernate-core`
  - `dynamic-datasource-spring-boot-starter`, `shardingsphere-jdbc-*`, `jooq`
- **Databases & Connection Pools**:
  - Drivers: `mysql-connector-j` / `mysql-connector-java`, `postgresql`, `ojdbc8`/`ojdbc11`, `DmJdbcDriver*` (达梦), `kingbase8`, `mariadb-java-client`, `mssql-jdbc`, `spring-boot-starter-data-mongodb`, `clickhouse-jdbc`
  - Pools: `druid-spring-boot-starter` / `druid`, `HikariCP`
  - Migrations: `flyway-core`, `liquibase-core`
  - Inspect `application*.yml`/`properties` (`spring.datasource.url`, `driver-class-name`) and `docker-compose*.yml` (`image: mysql:8.0`, etc.) to determine both the database type and whether the server version is pinned in infra configs.
- **Caching**:
  - `spring-boot-starter-data-redis`, `lettuce-core`, `jedis`, `redisson-spring-boot-starter` / `redisson`
  - Local cache: `caffeine`, `ehcache`, `jetcache`
  - Check `application*.yml` for `spring.redis.*` / `spring.data.redis.*` (standalone vs cluster vs sentinel).
- **Message Queues**:
  - Kafka: `spring-kafka`, `kafka-clients`
  - RabbitMQ: `spring-boot-starter-amqp`, `amqp-client`
  - RocketMQ: `rocketmq-spring-boot-starter`, `rocketmq-client`
  - Pulsar / ActiveMQ: `pulsar-client`, `spring-boot-starter-activemq`
  - Check `application*.yml` for `spring.kafka.*`, `spring.rabbitmq.*`, `rocketmq.*`.
- **Security, API Docs, Scheduling, Utilities**:
  - Auth: `spring-boot-starter-security`, `sa-token-spring-boot*-starter`, `shiro-spring`, `jjwt` / `java-jwt`
  - API Docs: `knife4j-openapi*-spring-boot-starter`, `springdoc-openapi-*`, `springfox-*`
  - Scheduling: `xxl-job-core`, `quartz`, `powerjob-worker`
  - Utilities: `lombok`, `mapstruct`, `hutool-all` / `hutool-*`, `fastjson2` / `fastjson` / `jackson-*`

## 3. Code-Level Conventions & Encapsulated Modules

Sample key Java/Kotlin packages to identify:
- Namespace style (`jakarta.*` vs `javax.*`)
- Unified API response wrapper (e.g., `R<T>`, `Result<T>`, `AjaxResult`)
- Global exception handler (`@RestControllerAdvice` / `@ControllerAdvice`)
- MyBatis-Plus conventions (`BaseMapper`, `IService`, `ServiceImpl`, `MetaObjectHandler` auto-fill, `@TableLogic`, pagination interceptor)
- Shared modules in multi-module setups (e.g., `*-common`, `*-api`, `*-framework`, `*-core`)
- Code quality plugins (`spotless`, `checkstyle`, `pmd`, `jacoco` in `pom.xml`/`build.gradle`) and test skip defaults (`<maven.test.skip>true</maven.test.skip>`)
- **Negative Inventory Checks**: Explicitly verify whether Swagger/Knife4j/SpringDoc, `@TableLogic`, `MetaObjectHandler`, `@RestControllerAdvice`, Maven Wrapper (`mvnw`), or Spring Cloud Gateway are actually present vs absent.
