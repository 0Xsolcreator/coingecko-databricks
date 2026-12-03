# CLAUDE.md — Agent Context for coingecko-databricks

This file is read automatically at the start of every Claude Code session.
It gives you the context you need to work in this repo without re-deriving decisions already made.

---

## Project Overview

A data analytics platform built on Databricks (Community Edition) using the CoinGecko API.
The goal is to build multiple crypto market analyses (market share by category, meme coin lifecycle,
treasury risk, etc.) on top of a shared, reusable ingestion layer.

**Current use case in progress:** Market share by category (Option 1).

---

## Architecture: Medallion (Bronze → Silver → Gold)

```
CoinGecko API
     │
     ▼
Bronze (coingecko_bronze.*)   Raw API responses, append-only, timestamped
     │
     ▼
Silver (coingecko_silver.*)   Typed, cleaned, deduplicated — latest snapshot per entity
     │
     ▼
Gold   (coingecko_gold.*)     Analytics-ready aggregations per use case
     │
     ▼
Analysis notebooks            Charts, insights, dashboards
```

See `docs/decisions/001-medallion-architecture.md` for the reasoning.

---

## Connector Pattern

```
connectors/
└── coingecko/
    ├── base.py                   CoinGeckoBase — HTTP session, _get(), rate limiting only
    ├── client.py                 CoinGeckoClient(CategoriesClient, CoinsClient) — compose all entities
    ├── categories/
    │   ├── client.py             CategoriesClient(CoinGeckoBase)
    │   └── models.py             Category(BaseModel) with to_record()
    └── coins/
        ├── client.py             CoinsClient(CoinGeckoBase)
        └── models.py             CoinMarket(BaseModel), ROI(BaseModel) with to_record()
```

**How to add a new entity (e.g. trending coins):**
1. Create `connectors/coingecko/trending/` with `client.py` and `models.py`
2. `TrendingClient` extends `CoinGeckoBase` — add API methods there
3. Define a `Trending(BaseModel)` with `to_record()` in `models.py`
4. Add `TrendingClient` to the inheritance chain in `connectors/coingecko/client.py`
5. Nothing else changes

See `docs/decisions/002-connector-inheritance.md` for the reasoning.

---

## Validation Pattern (Pydantic)

Every API response is validated via `model_validate()` before it touches Spark.
Validation happens inside the entity client, not in the notebook.

```python
# In entity client — always do this, never return raw dicts
raw = self._get("coins/categories", {...})
return [Category.model_validate(item) for item in raw]

# In models.py — to_record() is the boundary between typed Python and Spark
def to_record(self) -> dict:
    # flatten nested fields here (e.g. roi → roi_times, roi_currency, roi_percentage)
    # exclude fields not useful for analytics (image URLs, sparklines)
```

**Rules:**
- `id` and `name` are always non-optional — if CoinGecko stops sending them, fail loudly
- All numeric fields are `Optional[float]` — API can return null for any metric
- Nested objects (e.g. `roi`) get their own model and are flattened in `to_record()`
- Never put flattening logic in notebooks — it belongs on the model

See `docs/decisions/003-pydantic-validation.md` for the reasoning.

---

## Notebook Structure

```
notebooks/
├── utils/
│   └── setup_path.py        %run this first — adds repo root to sys.path
├── bronze/01_ingest.py      Run 1st — fetches API, writes raw Delta tables
├── silver/02_transform.py   Run 2nd — cleans, types, deduplicates
├── gold/03_market_share.py  Run 3rd — aggregates, calculates share metrics
└── analysis/04_*.py         Run 4th — charts and insights
```

**Every notebook that imports from `connectors/` must start with:**
```python
# MAGIC %run ../utils/setup_path
```

**API key:** read from cluster environment variable `COINGECKO_API_KEY` (set once in Compute → cluster → Edit → Advanced → Environment Variables). The widget is a fallback for ad-hoc overrides only. Never hardcoded. On paid tier, migrate to `dbutils.secrets`.

See `docs/decisions/004-notebook-structure.md` for the reasoning.

---

## Databricks Community Edition Constraints

- No Unity Catalog — databases are `coingecko_bronze`, `coingecko_silver`, `coingecko_gold`
- No Jobs scheduler — notebooks are triggered manually or via external cron + REST API
- No `dbutils.secrets` — API key passed via widget
- Single-node cluster, shuts down after inactivity
- Pydantic 2.x is available on DBR 13+; if on older runtime add `%pip install pydantic>=2.0`

---

## Local Development

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

- `pyrightconfig.json` configures Pyright/Pylance to find the venv and stubs
- `stubs/databricks_stubs.pyi` types `spark`, `dbutils`, `display` for local IDE use
- `spark` and `dbutils` are Databricks runtime globals — they don't exist locally, which is expected

---

## Rules for Every Agent Session

1. **Before writing any code**, read the relevant ADRs in `docs/decisions/` to understand prior decisions.
2. **If you make an architectural decision** — new pattern, replacing something, changing structure — create a new ADR in `docs/decisions/` numbered sequentially from the last one.
3. **If you replace an existing pattern**, update the replaced ADR's status to `Superseded by ADR-XXX` and explain what changed in the new one.
4. **Commit the ADR** in the same commit as the code change it documents.
5. **Do not re-derive decisions already recorded** — if an ADR exists for it, follow it or explicitly supersede it with a new one.
