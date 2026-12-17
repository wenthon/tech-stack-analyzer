# Output Template for `技术栈.md`

Write `<project_root>/技术栈.md` using the structure below. Omit sections that do not apply to the repository (e.g., omit the Java section in a pure frontend project), and expand per sub-module in multi-module or monorepo projects. Never leave placeholder text.

> When `AGENTS.md` is generated alongside `技术栈.md`, keep `技术栈.md` as the authoritative **version & infrastructure baseline** and avoid duplicating long business/workflow redlines already enforced in `AGENTS.md` (reference `AGENTS.md` in Section 6).

```markdown
# 项目技术栈与开发规范清单

> 生成说明：本文档基于项目源码、依赖清单、锁文件及配置文件自动分析生成，用于作为后续开发与 AI 辅助编码的技术基线与规范约束。

## 1. 项目概览

- **项目名称**：<name>
- **项目形态**：<单仓前后端分离 / Monorepo / Spring Cloud 微服务 / 单体应用 / 纯前端 / 跨端应用>
- **目录与模块结构**：
  - `<path>`：<module role>
- **分析基准时间**：<YYYY-MM-DD>

## 2. 核心技术栈总览表

| 层级 / 类别 | 技术 / 组件 | 声明版本 | 锁定 / 实际版本 | 来源文件 | 用途说明 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 运行时 | JDK / Node.js | ... | ... | ... | ... |
| 核心框架 | ... | ... | ... | ... | ... |
| ... | ... | ... | ... | ... | ... |

## 3. 后端技术栈详情（如适用）

### 3.1 运行时与构建工具
- **JDK 版本**：...（注明来源：`pom.xml` / `build.gradle` / `Dockerfile`）
- **构建工具**：Maven / Gradle ...

### 3.2 核心框架与微服务治理
- **基础框架**：Spring Boot / Spring Cloud / Spring Cloud Alibaba 等及精确版本
- **服务治理与网关**：Nacos / Gateway / OpenFeign / Sentinel / Seata 等及版本

### 3.3 数据持久化与数据库
- **ORM / 数据中间件**：MyBatis-Plus / MyBatis / JPA / Dynamic-Datasource / Druid / HikariCP 等及版本
- **数据库类型与版本**：驱动版本（来源 `pom.xml`）+ 服务端版本（来自 `docker-compose.yml` 或标注 `未在仓库中显式锁定`）
- **数据库迁移工具**：Flyway / Liquibase 等（如有）

### 3.4 缓存与消息中间件
- **缓存**：Redis（客户端 Lettuce / Jedis / Redisson 及版本；部署模式：单机/哨兵/集群）
- **消息队列**：Kafka / RabbitMQ / RocketMQ 等及客户端/Starter 版本

### 3.5 安全认证、接口文档与基础工具库
- Sa-Token / Spring Security / Knife4j / SpringDoc / Hutool / MapStruct / Lombok / Fastjson2 / Jackson 等及版本

### 3.6 后端自研封装与公共模块
- 列出实际扫描到的公共模块与封装类（如统一返回体 `R`/`Result`、全局异常处理 `GlobalExceptionHandler`、基础实体 `BaseEntity`、MyBatis-Plus 自动填充处理器、自定义注解/拦截器等及所在文件路径）

## 4. 前端技术栈详情（如适用）

### 4.1 运行环境与包管理器
- **Node.js 版本**：...（来自 `engines.node` / `.nvmrc` / `.node-version` / `Dockerfile`）
- **包管理器与锁文件**：pnpm / npm / yarn / bun 及锁文件状态

### 4.2 核心框架、跨端能力与开发语言
- **前端框架**：Vue / React / Next.js / Nuxt 等及精确版本
- **跨端框架**：uni-app / Taro / Electron / Tauri 等及目标平台（来自 `manifest.json` / `package.json`）
- **开发语言与 TS 规范**：TypeScript 版本及 `tsconfig.json` 核心配置（`target`、`strict`、路径别名 `@/*` 等）

### 4.3 构建工具、UI 组件库与样式方案
- **构建工具及核心插件**：Vite / Webpack / Rspack 等及关键插件（如 `unplugin-auto-import`、`unplugin-vue-components`）
- **UI 组件库**：Element Plus / Ant Design / Naive UI / uView Plus / Vant 等及版本
- **CSS 与样式方案**：Tailwind CSS / UnoCSS / Sass / Less / PostCSS 等及版本

### 4.4 状态管理、路由、网络请求与生态库
- Pinia / Vuex / Redux / Zustand / Vue Router / React Router / Axios / Alova / ECharts / Dayjs / VueUse / i18n 等及版本

### 4.5 代码规范、质量门禁与测试工具
- ESLint / Prettier / Biome / Stylelint / Husky / lint-staged / Commitlint / Vitest / Jest / Playwright 等及配置文件路径
- **核心校验命令**（来自 `package.json` `scripts`）：列出开发、构建、Lint、类型检查、测试命令

### 4.6 前端自研 / 二次封装组件与公共能力清单
- **业务与通用封装组件**（来自 `src/components/` 等）：组件名称、文件路径、职责说明、注册/引入方式（全局/`easycom`/按需）
- **公共 Hooks / Composables / 工具库**（来自 `src/composables/`、`src/hooks/`、`src/utils/`）
- **网络请求与权限封装**（来自 `src/api/`、`src/router/`、`src/stores/`、`src/directives/`）

## 5. 基础设施与环境依赖（如适用）

- **容器与编排**：`Dockerfile` 基础镜像、`docker-compose*.yml` 中声明的中间件服务与镜像版本
- **CI/CD 与网关代理**：GitHub Actions / GitLab CI / Jenkinsfile / K8s 清单 / Nginx 配置等

## 6. 技术规范与风险清单

> 架构分层、日常开发红线与提交前工作流见根目录 [AGENTS.md](./AGENTS.md)；本节重点聚焦**版本兼容边界、依赖治理与未锁定基线风险**：

1. **版本锁定与依赖引入规范**
   - 严禁擅自升级核心运行时、主框架及 UI 库大版本；新增依赖必须兼容当前已锁定版本（明确列出关键版本边界，如 JDK / Spring Boot / `javax.*` vs `jakarta.*` / MyBatis-Plus / Node / Vue / TS / Element Plus）。
   - 优先使用仓库既有依赖能力（如已有 `dayjs`/`hutool`/`lodash-es`），避免引入功能重叠的同类库。
2. **否定清单 / 未采用常见组件（防 AI 脑补）**
   - 明确列出经过扫描确认**不存在/未启用**的常见组件或机制（例如：无前端工程、无 Swagger/Knife4j、无 `@TableLogic` / `MetaObjectHandler`、无 Maven Wrapper、非 Spring Cloud Gateway 等），禁止 AI 按默认习惯自行引入。
3. **公共能力与封装组件复用指针**
   - 列出第 3.6 / 4.6 节沉淀的公共包装类、请求拦截器、统一返回体、分布式锁/缓存封装与自研组件复用原则，避免重复造轮子（详细调用索引见 `AGENTS.md`）。
4. **代码质量与构建校验基线**
   - 列出开发完成前必须通过的校验命令（如 `pnpm lint`、`pnpm typecheck`、`mvn ...` 及默认跳过测试的显式开关参数）。
5. **待确认 / 未显式锁定项**
   - 明确列出仓库中仅见客户端/驱动、未在代码或 Compose 中固定服务端版本号的外部依赖（如生产数据库 MySQL 版本与驱动兼容性、Redis 服务端版本、MQ 服务端版本等），提醒团队补充基线。
```
