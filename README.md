# tech-stack-analyzer

一个遵循通用 **Agent Skills** 规范的跨平台 AI 辅助开发技能（Skill）。它能够自动读取项目源码、依赖清单、锁文件、中间件配置及工程化脚本，输出一份**版本精确、不编造、可直接作为后续开发约束**的技术栈清单文件 `技术栈.md` 到项目根目录。

适用于 **Claude Code**、**Antigravity**、**Codex**、**DeepSeek Harness**、**Hermes** 等支持 `SKILL.md` 的 AI 编程助手与智能体平台。

---

## 核心特性

- **版本高保真（Zero Fabrication）**：
  - 区分 **锁定/实际版本**（来自 `pnpm-lock.yaml` / `package-lock.json` / `yarn.lock` 或显式版本声明）、**声明范围/父工程托管**（如 `^3.4.0`、`managed by spring-boot-starter-parent`）与 **仅驱动/客户端版本**（未在仓库固定服务端版本号时明确标注待确认项）。
  - 自动解析 Maven `pom.xml` 中的 `${property}` 变量与 `<parent>` 继承属性。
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
    └── output-template.md         # 输出文件《技术栈.md》的标准模板与规范结构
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

- 「分析当前项目的技术栈，并在根目录生成 `技术栈.md` 作为后续开发规范」
- 「梳理这个仓库用到的框架、中间件、组件和精确版本，写入 `技术栈.md`」
- 「Audit the project tech stack and generate `技术栈.md`」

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

## 生成产物《技术栈.md》结构

Skill 执行完成后，会在目标项目根目录生成 `技术栈.md`，包含以下核心章节：

1. **项目概览**：项目名称、项目形态（前后端分离 / Monorepo / 微服务 / 单体 / 跨端）、模块目录结构
2. **核心技术栈总览表**：层级、组件名、声明版本、锁定/实际版本、来源文件与用途
3. **后端技术栈详情**（如适用）：JDK、构建工具、核心框架、ORM 与数据库、Redis、MQ、安全/文档/工具库、后端自研公共模块
4. **前端技术栈详情**（如适用）：Node/包管理器、框架与跨端方案、TypeScript 规范、构建工具、UI 组件库、状态/路由/网络请求、工程化与校验命令、自研/二次封装组件清单
5. **基础设施与环境依赖**（如适用）：Dockerfile、Docker Compose 镜像版本、CI/CD
6. **后续开发技术规范要求**：版本锁定边界、编码范式约束、公共封装复用要求、质量校验命令以及未显式锁定服务端版本的待确认清单
