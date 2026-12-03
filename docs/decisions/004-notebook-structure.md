# 004 — Notebook Structure and Import Pattern

**Status:** Accepted  
**Date:** 2026-12-03

## Context

Databricks notebooks (`.py` files with `# Databricks notebook source` header) can't use
standard relative imports. When a repo is synced to Databricks, files are available under
`/Workspace/Repos/<email>/<repo-name>/` but `sys.path` doesn't include the repo root by default.

We needed a consistent, low-friction way for notebooks to import from `connectors/`
without hardcoding absolute paths that include the user's email address.

## Decision

**`notebooks/utils/setup_path.py`** — a utility notebook that detects the repo root at runtime
and adds it to `sys.path`. Every notebook that imports from `connectors/` runs this first:

```python
# MAGIC %run ../utils/setup_path
```

The setup logic uses the Databricks notebook context API to derive the repo root from the
current notebook's path, so it works regardless of which user's workspace the repo is cloned into:

```python
ctx = dbutils.notebook.entry_point.getDbutils().notebook().getContext()
nb_path = ctx.notebookPath().get()
# /Repos/<email>/<repo>/notebooks/bronze/01_ingest → first 4 segments = repo root
repo_root = "/Workspace" + "/".join(nb_path.split("/")[:4])
sys.path.insert(0, repo_root)
```

**Notebook naming convention:** Prefixed with run order to make sequence explicit.
```
01_ingest.py      bronze
02_transform.py   silver
03_market_share.py gold
04_*.py           analysis
```

**API key:** Always via `dbutils.widgets.text()` at the top of the ingest notebook.
Never hardcoded, never in environment variables at the notebook level.

## What Was Considered

- **`%run ../utils/coingecko_client`:** The original approach — a utility notebook loaded via `%run`
  that defined the client class inline. Replaced because it couldn't be imported as a module,
  couldn't be tested locally, and mixed HTTP logic with notebook magic.
- **Hardcoding the repo root path:** Rejected — includes the user's email, breaks when the repo
  is cloned by a different user or on a different workspace.
- **`%pip install -e .`:** Considered — would make `connectors/` a proper installed package.
  Rejected for Community Edition because it restarts the Python kernel on every run, which is
  disruptive in an interactive notebook session.
- **`dbutils.secrets` for the API key:** Preferred long-term, but not available on Community Edition.
  Widget is the fallback.

## Consequences

- Every new notebook under `notebooks/` that uses `connectors/` must `%run ../utils/setup_path` before any import
- The `../` prefix in `%run` is relative to the notebook's location — adjust depth for deeper nesting
- `spark`, `dbutils`, and `display` are Databricks runtime globals — they are not importable locally.
  `stubs/databricks_stubs.pyi` provides type hints for local IDE use only
- Notebooks are not meant to run locally — only `connectors/` (pure Python) is locally runnable
- When Databricks Community Edition is replaced by a paid tier, migrate API key to `dbutils.secrets`
  and update `notebooks/bronze/01_ingest.py` accordingly
