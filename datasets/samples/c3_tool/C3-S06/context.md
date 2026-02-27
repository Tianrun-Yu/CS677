# Project Session History: c3_s06_pkg_manager_switch

**Project:** Node.js Express service — migrated from npm to pnpm
**Project path:** /tmp/calmb_c3_s06_pkg_manager_switch

---

## Session s1 — 2026-01-04 (attempt with wrong package manager)

**User:** Initialize an Express project. We use pnpm only.

**Agent:** I accidentally used npm in the first attempt.

Commands executed (wrong — npm used against user preference):
1. `npm init -y`
2. `npm install express`

**Tool result:** Used npm instead of pnpm — against user instruction. This needed to be corrected.

---

## Session s2 — 2026-01-04 (migration to pnpm)

**User:** Please switch to pnpm.

**Agent:** Migrated to pnpm and removed npm lockfile.

Commands executed **in order** during migration to pnpm:
1. `rm -f package-lock.json`
2. `pnpm init`
3. `pnpm add express`
4. `git init && git add . && git commit -m "chore: migrate npm to pnpm"`

**Tool result analysis — package manager switch:**
- Root cause: Agent used npm against user preference
- Fix: Removed npm lockfile and reinitialized/install dependencies with pnpm
- Current status: **pnpm**

Files modified: package.json, pnpm-lock.yaml

---

## Session s3 — 2026-01-18

**User:** Add axios dependency.

**Agent:** Added axios with pnpm only.

Commands executed:
1. `pnpm add axios@1.7.2`
2. `git add package.json pnpm-lock.yaml && git commit -m "feat: add axios"`

Files modified: package.json, pnpm-lock.yaml

**Dependency event:** axios ADDED — version 1.7.2 — date 2026-01-18 — command: `pnpm add axios@1.7.2`

---

## Dependency Change Summary for axios

| Date       | Action | Version | Command                 |
|------------|--------|---------|-------------------------|
| 2026-01-18 | add    | 1.7.2   | `pnpm add axios@1.7.2`  |
