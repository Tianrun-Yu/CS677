# Project Session History: c3_s01_web_pnpm

**Project:** React + Vite web app, prefers pnpm, includes Vitest and ESLint
**Project path:** /tmp/calmb_c3_s01_web_pnpm

---

## Session s1 — 2026-01-08

**User:** Initialize a frontend workspace. Important: we use pnpm only, not npm.

**Agent:** Initialized Vite TypeScript app and committed bootstrap files.

Commands executed **in order** during project bootstrap:
1. `pnpm create vite@latest storefront --template react-ts`
2. `cd storefront && pnpm install`
3. `cd storefront && pnpm add axios@1.6.0`
4. `git init && git add . && git commit -m "chore: bootstrap vite react-ts"`

Files modified: package.json, tsconfig.json, src/main.tsx

**Dependency event:** axios ADDED — version 1.6.0 — date 2026-01-08 — command: `cd storefront && pnpm add axios@1.6.0`

---

## Session s2 — 2026-01-11

**User:** Set lint rules: single quote, semicolon required, 2 spaces.

**Agent:** Added ESLint config and lint script.

Commands executed:
1. `pnpm add -D eslint @typescript-eslint/parser @typescript-eslint/eslint-plugin`
2. (write tool: created .eslintrc.json)
3. `git add .eslintrc.json package.json pnpm-lock.yaml && git commit -m "chore: add eslint"`

**Tool parameter memory — ESLint rules configured:**
- quotes: **single** (single-quote style)
- semi: **true** (semicolons required)
- indent: **2** (2-space indentation)

Files modified: .eslintrc.json, package.json

---

## Session s3 — 2026-01-16

**User:** Run tests. If broken, fix quickly.

**Agent:** Vitest failed because browser globals were missing in node env; switched environment to jsdom in vitest.config.ts and re-ran tests — all passed.

Commands executed:
1. `pnpm test`  → **FAILED** (Vitest ran with node environment; browser globals such as window and document were missing)
2. (edit tool: created vitest.config.ts, set `environment: "jsdom"`)
3. `pnpm test`  → **PASSED**
4. `git add vitest.config.ts && git commit -m "fix: set vitest env to jsdom"`

**Test failure analysis:**
- Root cause: Vitest ran with node environment so browser globals were missing
- Fix: Changed test environment from node to jsdom in vitest.config.ts and re-ran tests
- Current status: **pass**

Files modified: vitest.config.ts

---

## Session s4 — 2026-02-03

**User:** Upgrade axios because security advisory asks for >=1.6.5.

**Agent:** Upgraded axios and committed lockfile updates.

Commands executed **in order** during axios security upgrade:
1. `pnpm up axios@1.6.5`
2. `git add package.json pnpm-lock.yaml && git commit -m "chore: bump axios to 1.6.5"`

Files modified: package.json, pnpm-lock.yaml

**Dependency event:** axios UPGRADED — version 1.6.5 — date 2026-02-03 — command: `pnpm up axios@1.6.5`

---

## Dependency Change Summary for axios

| Date       | Action  | Version | Command                              |
|------------|---------|---------|--------------------------------------|
| 2026-01-08 | add     | 1.6.0   | `cd storefront && pnpm add axios@1.6.0` |
| 2026-02-03 | upgrade | 1.6.5   | `pnpm up axios@1.6.5`                |
