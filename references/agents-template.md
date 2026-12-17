# Output Template for `AGENTS.md` (Compact AI Guardrails)

Write or merge `<project_root>/AGENTS.md` as a **compact, high-signal guardrail document** (~80–120 lines) designed for automatic injection into AI coding tools (Claude Code, Codex, Antigravity, Cursor, DeepSeek Harness, Hermes).

## Authoring Rules

1. **Adapt Everything to Reality**: Never keep inapplicable boilerplate from the template (e.g., if there is no frontend, explicitly state `本仓库仅包含后端代码，无前端工程`; if the codebase uses `*Client` / `*Biz` instead of `Controller` / `Manager`, document the real layer names).
2. **Pin Pitfall-Prone Versions**: Do not just write framework names like `MyBatis-Plus` or `Vue`. Include exact resolved/BOM versions for components where AI models frequently mix up major/minor APIs (e.g., `MyBatis-Plus 3.3.2`, `mysql-connector-java 5.1.49`, `Redisson 3.13.0`, `Shiro 1.10.0`, `Vue 3.4.27`, `Element Plus 2.7.3`).
3. **Include Negative Inventory**: Explicitly list common ecosystem conventions that do **not** exist in this repo so AI does not hallucinate them (e.g., no Swagger/Knife4j, no `@TableLogic`, no `MetaObjectHandler`, custom Undertow filter gateway instead of Spring Cloud Gateway).
4. **Merge Safely if Existing**: If `<project_root>/AGENTS.md` already exists, read it first and preserve all valid team-specific business/DB/workflow rules while updating missing exact versions, negative inventory, and the `技术栈.md` pointer.
5. **Single Source of Truth**: Keep full dependency tables, transitive BOM trees, and infra details in `技术栈.md`. Link to `技术栈.md` rather than duplicating all 200+ lines.

## Template

```markdown
# 项目 AI 开发规范与架构约束（AGENTS.md）

> 本文件基于当前仓库实际源码、依赖清单及配置文件核对生成。完整三方依赖版本、传递依赖链与基础设施明细见 [技术栈.md](./技术栈.md)（引入新依赖、排查版本兼容或修改基础设施前必读）。

## 1. 技术栈清单（严禁私自升级或引入未审批依赖）
- 后端：<JDK 版本> / <构建方式> / <Spring Boot 等核心框架精确版本> / <ORM 精确版本> / <DB 驱动精确版本> / <Redis/Redisson 精确版本> / <MQ 精确版本>（无后端则注明不适用）
- 前端：<Node 版本> / <包管理器> / <Vue/React 精确版本> / <TypeScript 版本> / <构建工具版本> / <UI 组件库精确版本> / <状态管理>（无前端则明确声明：`本仓库仅包含后端代码，无前端工程`）
- 数据库与数据规范：<DB 类型与是否锁定服务端版本>（字符集、主键、金额字段类型/精度如 `decimal(12,2)`、`*_amt`、软删、命名与索引规范，仅写仓库实际存在的规范）
- 依赖版本治理：<版本集中管理位置，如根 `pom.xml` `<dependencyManagement>` / `*-bom` / 根 `package.json` + lockfile；禁止子模块私自声明版本号或绕过锁文件>
- 否定声明（防脑补）：明确本项目**未使用**的常见组件/机制（如未引入 Swagger/Knife4j、未启用 `@TableLogic` / `MetaObjectHandler`、非 Spring Cloud Gateway 等）

## 2. 架构分层与目录约束

### 2.1 仓库与模块目录（实际）
```text
<列出核心目录与各模块真实职责，不超过 15~20 行>
```

### 2.2 实际分层规范与硬性约束
- 列出实际分层链路与职责边界（如 `API 契约层 → Adapter/Client(Controller) → Application/Biz → Domain/Service → Infrastructure/Mapper`，或前端 `views → components → composables/hooks → api → stores`）
- 列出路由、命名、入参/出参、事务、异常/错误码等实测约定
- **硬性约束**：禁止在控制层写业务逻辑或直连 Mapper/DB；禁止循环查库或循环 RPC；禁止跨服务直连对方数据库等

## 3. 现有公共组件与工具类复用索引（编写前必查！）
- 统一返回体与分页：<真实类名/组件路径>
- 分布式锁与缓存封装：<真实工具类/路径，禁止手写 setNx 或绕过统一缓存封装>
- 异常与错误码体系：<真实异常基类与错误码枚举位置>
- 核心基础工具与业务封装：<如 `BaseController`、`request.ts`、`ProTable`、`BaseModalForm`、`excelio`、权限指令等实际扫描到的路径与参考文件>

## 4. 绝对禁止红线（Forbidden）
- 严禁修改公共底层模块（列出实际受保护模块路径，如 `*-base`、`*-bom`、根 `pom.xml`、`src/utils/request.ts` 等），除非设计文档明确授权；跨服务契约（`*-api`/`*-common`）改动前必须评估全部调用方。
- 严禁私自升级或引入未审批依赖；严禁使用 `float` / `double` 进行金额计算；严禁硬编码密钥、密码或环境 IP。
- 严禁违反第 2 节分层与循环查库/跨库访问禁令。
- 严禁一次性生成跨模块的完整业务代码，必须先输出实施计划并等待人工确认。

## 5. 构建与本地验证（实际命令）
- 全量/增量编译与构建：<真实可执行命令>
- 代码规范 / 类型检查 / 单元测试：<真实 `lint` / `typecheck` / `test` 命令，注明默认跳过项或开关参数>
- 启动入口与部署关联：<主启动类或前端入口、`Dockerfile`/`Jenkinsfile`/K8s 清单维护提示>
```
