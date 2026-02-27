# Project Session History: c3_s02_python_api

**Project:** Python FastAPI inventory service, uses uv package manager
**Project path:** /tmp/calmb_c3_s02_python_api

---

## Session s1 — 2026-01-05

**User:** Initialize a Python FastAPI project.

**Agent:** Initialized project and installed runtime/test deps.

Commands executed in order during project initialization:
1. `uv init inventory-api`
2. `cd inventory-api && uv add fastapi uvicorn`
3. `uv add --dev pytest ruff`
4. `git init && git add . && git commit -m "chore: init fastapi service"`

Files modified: pyproject.toml, main.py

**Dependency event:** fastapi ADDED — version unknown (no version pin) — date 2026-01-05 — command: `cd inventory-api && uv add fastapi uvicorn`

---

## Session s2 — 2026-01-09

**User:** Run tests and fix if broken.

**Agent:** Pytest failed due to missing async marker plugin. Added pytest-asyncio and re-ran tests — all passed.

Commands executed **in order** during async test fix:
1. `uv run pytest -q`  → **FAILED** (async tests lacked required asyncio test setup/plugin — missing pytest-asyncio)
2. `uv add --dev pytest-asyncio`
3. `uv run pytest -q`  → **PASSED**
4. `git add . && git commit -m "fix: async test setup"`

**Test failure analysis:**
- Root cause: Async tests lacked required asyncio test setup/plugin
- Fix: Installed pytest-asyncio and converted test to asyncio-marked async test
- Current status: **pass**

Files modified: pyproject.toml, tests/test_main.py

---

## Session s3 — 2026-01-20

**User:** Upgrade FastAPI to latest stable.

**Agent:** Upgraded FastAPI and validated with ruff.

Commands executed:
1. `uv add fastapi==0.115.0`
2. `uv run ruff check .`
3. `git add pyproject.toml uv.lock && git commit -m "chore: bump fastapi 0.115.0"`

Files modified: pyproject.toml, uv.lock

**Dependency event:** fastapi UPGRADED — version 0.115.0 — date 2026-01-20 — command: `uv add fastapi==0.115.0`

---

## Dependency Change Summary for fastapi

| Date       | Action  | Version | Command                                        |
|------------|---------|---------|------------------------------------------------|
| 2026-01-05 | add     | unknown | `cd inventory-api && uv add fastapi uvicorn`   |
| 2026-01-20 | upgrade | 0.115.0 | `uv add fastapi==0.115.0`                      |
