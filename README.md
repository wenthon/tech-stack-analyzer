# tech-stack-analyzer

一个遵循通用 **Agent Skills** 规范的跨平台 AI 辅助开发技能（Skill）。它能够自动读取项目源码、依赖清单、锁文件、中间件配置及工程化脚本，在项目根目录生成**「双层联动」开发规范组合**：

- **`技术栈.md`（全量基线档案）**：版本精确、含传递依赖与基础设施明细的完整技术栈清单（按需查阅，不浪费每轮上下文）。
- **`AGENTS.md`（精简常驻强约束，~80–120 行）**：专为 AI 工具自动注入上下文设计的精简护栏，锁死易错版本号、否定声明（防脑补）、真实架构分层、公共组件复用索引、开发红线与本地验证命令，并指向 `技术栈.md`。

适用于 **Claude Code**、**Antigravity**、**Codex**、**DeepSeek Harness**、**Hermes** 等支持 `SKILL.md` 的 AI 编程助手与智能体平台。

---

## 核心特性

- **双层联动与零漂移**：
  - `AGENTS.md` 聚焦“日常写代码的交通规则”（约 80~120 行），自动适配真实项目目录与命名（若已有 `AGENTS.md` 则安全合并而非粗暴覆盖）。
  - `技术栈.md` 沉淀“全量版本账本与基础设施细节”，避免冗长表格稀释 AI 对核心红线的注意力。
- **版本高保真（Zero Fabrication）**：
  - 区分 **锁定/实际版本**（来自 `pnpm-lock.yaml` / `package-lock.json` / `yarn.lock`、父 POM/BOM 或显式版本声明）、**声明范围/父工程托管**（如 `^3.4.0`、`managed by spring-boot-starter-parent`）与 **仅驱动/客户端版本**（未在仓库固定服务端版本号时明确标注待确认项）。
  - 自动解析 Maven `pom.xml` 中的 `${property}` 变量与 `<parent>` 继承属性，并支持探测本地 `~/.m2/repository` 中已缓存的公司/私有父 POM。
- **否定清单（防 AI 脑补）**：自动核查并显式声明仓库中**未采用**的常见组件/机制（如无前端工程、未启用 Swagger/Knife4j、`@TableLogic`、`MetaObjectHandler`、非 Spring Cloud Gateway、无 Maven Wrapper 等），防止 AI 按惯例自行加料。
- **全栈与跨端覆盖**：
  - **Java / JVM 后端**：JDK 版本、构建工具（Maven / Gradle / Version Catalog）、Spring Boot / Spring Cloud / Alibaba、ORM 中间件（MyBatis-Plus / MyBatis / JPA）、数据库及连接池（MySQL / PostgreSQL / 达梦 / Druid / HikariCP）、缓存（Redis / Redisson / Lettuce / Caffeine）、消息队列（Kafka / RabbitMQ / RocketMQ）、安全认证与接口文档（Sa-Token / Spring Security / Knife4j / SpringDoc）。
  - **前端与跨端**：Node.js 版本与包管理器、核心框架（Vue 2/3 / React / Next.js / Nuxt）、跨端框架（uni-app `manifest.json` & `pages.json` / Taro / Electron / Tauri）、TypeScript（`tsconfig.json` 严格度与路径别名）、构建工具（Vite / Webpack / Rspack）、UI 组件库（Element Plus / Ant Design / Naive UI / uView Plus / Vant）、代码规范（ESLint / Prettier / Biome / Stylelint / Husky）。
  - **基础设施与其他语言**：Dockerfile 基础镜像、`docker-compose*.yml` 服务镜像版本、CI/CD、数据库迁移脚本（Flyway / Liquibase / Prisma），以及 Python / Go / Rust 基础清单。
- **项目自研封装识别**：不仅罗列第三方库，还会定位并梳理 `src/components/`、`src/composables/`、`src/hooks/`、`src/utils/`、`src/api/`、`common/`、`framework/` 等目录下的项目自研/二次封装组件、请求拦截器、统一返回体与全局异常处理。
- **密钥安全脱敏**：扫描 `application*.yml` / `.properties` 等配置时自动过滤并脱敏密码、Token、Secret 等敏感字段。
- **渐进式披露（Progressive Disclosure）**：`SKILL.md` 保持精简，各技术域清单拆分为独立的 `references/*.md`，按项目类型按需加载；附带零第三方依赖的 Python 3 标准库扫描脚本 `scripts/scan_stack.py`（无 Python 环境时 AI 亦可直接按指南手动分析）。

---

## 目录结构

```text
tech-stack-analyzer/
├── SKILL.md                       # Skill 主入口与执行工作流（YAML Frontmatter + Markdown）
├── README.md                      # 仓库说明文档
├── .gitignore
├── scripts/
│   └── scan_stack.py              # 纯 Python 标准库项目技术栈扫描脚本（输出结构化 JSON）
└── references/
    ├── java-jvm.md                # Java / JVM / Spring 生态核查指南
    ├── frontend-node.md           # 前端 / Node.js / uni-app 生态核查指南
    ├── other-and-infra.md         # 容器 / CI / 数据库迁移 / Python / Go / Rust 核查指南
    ├── output-template.md         # 输出文件《技术栈.md》的标准模板与规范结构
    └── agents-template.md         # 精简常驻规范《AGENTS.md》的标准模板与合并规则
```

---

## 安装与部署（多 AI 工具通用）

将本仓库克隆到对应 AI 工具的 Skills 目录即可使用（目录名保持为 `tech-stack-analyzer`）。

### 1. Antigravity

- **全局安装**（所有项目生效）：
  ```bash
  git clone git@github.com:wenthon/tech-stack-analyzer.git ~/.gemini/config/skills/tech-stack-analyzer
  ```
- **项目级安装**（随代码仓库共享）：
  ```bash
  git clone git@github.com:wenthon/tech-stack-analyzer.git <你的项目根目录>/.agents/skills/tech-stack-analyzer
  ```

### 2. Claude Code

- **全局安装**：
  ```bash
  git clone git@github.com:wenthon/tech-stack-analyzer.git ~/.claude/skills/tech-stack-analyzer
  ```
- **项目级安装**：
  ```bash
  git clone git@github.com:wenthon/tech-stack-analyzer.git <你的项目根目录>/.claude/skills/tech-stack-analyzer
  ```

### 3. Codex / DeepSeek Harness / Hermes / 其他 Agent 工具

将仓库克隆到对应工具读取的全局 Skills 目录或通用 `.agents/skills/` 目录：

```bash
# Codex 全局目录示例
git clone git@github.com:wenthon/tech-stack-analyzer.git ~/.codex/skills/tech-stack-analyzer

# 通用项目级标准目录（多工具兼容）
git clone git@github.com:wenthon/tech-stack-analyzer.git <你的项目根目录>/.agents/skills/tech-stack-analyzer
```

> Windows PowerShell 用户可将路径中的 `~` 替换为 `$HOME`（例如 `$HOME\.gemini\config\skills\tech-stack-analyzer` 或 `$HOME\.claude\skills\tech-stack-analyzer`）。

---

## 使用方法

### 在 AI 编程工具中触发

打开任意待分析的项目目录后，直接向 AI 发出如下指令即可：

- 「分析当前项目的技术栈，并在根目录生成 `技术栈.md` 和精简版 `AGENTS.md` 开发规范」
- 「梳理这个仓库用到的框架、中间件、组件和精确版本，写入 `技术栈.md`」
- 「Audit the project tech stack and generate `技术栈.md` and `AGENTS.md`」

### 单独运行扫描脚本（可选）

如果需要先获取项目依赖与配置的原始 JSON 摘要，可直接运行内置扫描脚本（仅依赖 Python 3.8+ 标准库）：

```bash
python scripts/scan_stack.py /path/to/your-project
```

也可输出到文件：

```bash
python scripts/scan_stack.py /path/to/your-project --out stack-raw.json
```

---

## 生成产物结构（双文件组合）

Skill 执行完成后，会在目标项目根目录生成以下两个文件：

### 1. `技术栈.md`（全量基线档案）
1. **项目概览**：项目名称、项目形态（前后端分离 / Monorepo / 微服务 / 单体 / 跨端）、模块目录结构
2. **核心技术栈总览表**：层级、组件名、声明版本、锁定/实际版本、来源文件与用途
3. **后端技术栈详情**（如适用）：JDK、构建工具、核心框架、ORM 与数据库、Redis、MQ、安全/文档/工具库、后端自研公共模块
4. **前端技术栈详情**（如适用）：Node/包管理器、框架与跨端方案、TypeScript 规范、构建工具、UI 组件库、状态/路由/网络请求、工程化与校验命令、自研/二次封装组件清单
5. **基础设施与环境依赖**（如适用）：Dockerfile、Docker Compose 镜像版本、CI/CD、K8s 清单
6. **技术规范与风险清单**：版本锁定边界、否定清单（未采用组件）、公共封装复用指针、构建校验命令与未显式锁定服务端版本的待确认清单

### 2. `AGENTS.md`（精简常驻约束，~80–120 行）
1. **技术栈清单与否定声明**：仅保留关键易错精确版本、数据库/数据规范、版本治理入口与“未采用组件”防脑补声明
2. **架构分层与目录约束**：真实模块目录、依赖方向、层职责与路由/命名硬性约束
3. **现有公共组件与工具类复用索引**：统一返回体、分页、分布式锁、缓存、异常/错误码及前端通用组件路径
4. **绝对禁止红线（Forbidden）**：受保护公共底层模块、金额精度、密钥安全、跨库/循环查库禁令及先出实施计划规则
5. **构建与本地验证**：实际可执行的构建/Lint/测试命令与启动入口（并链接至 `技术栈.md` 查阅完整依赖明细）
