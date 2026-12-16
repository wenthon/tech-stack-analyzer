# Frontend / Node.js Tech Stack Inspection Guide

Use this checklist when `package.json` or frontend source directories (`src/`, `pages/`, `app/`) are present.

## 1. Runtime, Package Manager & Version Resolution

- **Node.js Version**: Check `package.json` (`engines.node`, `volta`), `.nvmrc`, `.node-version`, `.tool-versions`, and `Dockerfile` (`FROM node:...`).
- **Package Manager**: Check `package.json` (`packageManager`) and lockfiles (`pnpm-lock.yaml`, `package-lock.json`, `yarn.lock`, `bun.lock`/`bun.lockb`), plus workspace configs (`pnpm-workspace.yaml`, `package.json` `workspaces`).
- **Version Fidelity**: Report **both** the declared semver range in `package.json` (e.g., `^3.4.0`) and the exact resolved version from the lockfile (e.g., `3.4.21`) when a lockfile is present.

## 2. Frameworks, Cross-Platform & Language

- **Core Frameworks**:
  - Vue: `vue` (distinguish Vue 2 vs Vue 3), `nuxt`, `vitepress`
  - React: `react`, `react-dom`, `next`, `umi`, `@remix-run/*`
  - Others: `@angular/core`, `svelte`, `@sveltejs/kit`, `solid-js`, `astro`
- **Cross-Platform / Mobile / Desktop**:
  - `uni-app`: `@dcloudio/uni-app`, `@dcloudio/vite-plugin-uni`, `@dcloudio/uni-ui`; inspect `manifest.json` (`vueVersion`, target platforms `mp-weixin`, `h5`, `app-plus`) and `pages.json` (`easycom`, `tabBar`, subpackages)
  - `Taro`: `@tarojs/taro`, `@tarojs/components`
  - Desktop/Native: `electron`, `@tauri-apps/api`, `react-native`, `expo`
- **Language & TypeScript**:
  - `typescript`, `vue-tsc`
  - Read `tsconfig.json` (and referenced `tsconfig.app.json`/`tsconfig.node.json`) for `target`, `module`, `moduleResolution`, `strict`, `jsx`, and path aliases (`paths`, e.g., `@/*`).

## 3. Build Tools, UI Libraries & Ecosystem

- **Bundlers & Build Plugins**:
  - `vite`, `webpack`, `@vue/cli-service`, `rspack`, `@rsbuild/core`, `rollup`, `esbuild`, `tsup`, `babel` / `@swc/core`
  - Read `vite.config.*` / `vue.config.*` / `webpack.config.*` for key plugins: `unplugin-auto-import`, `unplugin-vue-components` (auto-import resolvers!), `vite-plugin-svg-icons`, `vite-plugin-compression`, proxy rules, CSS preprocessors.
- **UI Component Libraries & Styling**:
  - `element-plus`, `element-ui`, `ant-design-vue`, `antd`, `naive-ui`, `@arco-design/web-vue`, `@arco-design/web-react`, `vant`, `uview-plus`, `uview-ui`, `tdesign-*`, `shadcn` / `@radix-ui/*`
  - Styling: `tailwindcss`, `unocss`, `sass`/`sass-embedded`, `less`, `postcss`, `autoprefixer`
- **State, Routing, Network & Utilities**:
  - State: `pinia`, `vuex`, `@reduxjs/toolkit`, `zustand`, `mobx`, `jotai`
  - Routing: `vue-router`, `react-router-dom`
  - HTTP / Data Fetching: `axios`, `alova`, `@tanstack/react-query`, `@tanstack/vue-query`, `swr`, `uni.request` wrapper
  - Icons/Charts/Utils: `@element-plus/icons-vue`, `@iconify/*`, `lucide-vue-next`/`lucide-react`, `echarts`, `dayjs`, `lodash-es`, `vue-i18n`, `@vueuse/core`

## 4. Code Standards, Tooling & Testing

- **Linters & Formatters**:
  - `eslint` (`eslint.config.*` flat config vs `.eslintrc*`), `@typescript-eslint/*`, `eslint-plugin-vue`, `eslint-plugin-react*`
  - `prettier`, `@biomejs/biome`, `stylelint`
  - Git hooks: `husky`, `lint-staged`, `@commitlint/cli`, `@commitlint/config-conventional`
- **Testing**: `vitest`, `jest`, `@playwright/test`, `cypress`, `@vue/test-utils`, `@testing-library/*`
- **NPM Scripts**: Record exact commands from `package.json` `scripts` (`dev`, `build`, `lint`, `typecheck` / `type-check`, `test`).

## 5. Self-Encapsulated Components & Modules

Inspect `src/components/`, `src/composables/`, `src/hooks/`, `src/utils/`, `src/api/`, `src/directives/`, `src/layouts/`, and `src/stores/` (or `components/`, `utils/` in uni-app):
- List each key encapsulated component/module (e.g., `ProTable`, `BaseModal`, `SvgIcon`, `UploadFile`, `usePagination`, `request.ts`, `auth.ts`, permission directive `v-hasPermi`).
- Note how they are registered (global `app.component`, `unplugin-vue-components`, `easycom` in `pages.json`, or explicit import) so future development reuses them consistently.
