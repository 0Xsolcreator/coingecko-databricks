# 002 — Connector Structure: Inheritance Pattern

**Status:** Accepted  
**Date:** 2026-12-03

## Context

We needed a reusable, extensible structure for interacting with the CoinGecko API across
multiple notebooks and use cases. Requirements:
- One place to manage the HTTP session and API key — not repeated across notebooks
- Adding a new API endpoint (e.g. trending, coin history) should not change existing code
- Each entity's methods should be grouped and discoverable
- Should work as a standard Python import in Databricks Repos

An earlier version used a single monolithic class in a `notebooks/utils/coingecko_client.py`
notebook loaded via `%run`. This was replaced in favour of a proper Python package.

## Decision

A `connectors/coingecko/` Python package with a layered inheritance structure:

```
CoinGeckoBase          — HTTP session, _get(), rate limit constant. Never add API methods here.
      │
      ├── CategoriesClient(CoinGeckoBase)   — /coins/categories methods
      └── CoinsClient(CoinGeckoBase)         — /coins/markets methods

CoinGeckoClient(CategoriesClient, CoinsClient)   — single import point for notebooks
```

Each entity lives in its own subfolder (`categories/`, `coins/`) with two files:
- `client.py` — the subclass with API methods
- `models.py` — Pydantic models for that entity's responses

**To add a new entity:**
1. Create `connectors/coingecko/<entity>/client.py` with `<Entity>Client(CoinGeckoBase)`
2. Create `connectors/coingecko/<entity>/models.py` with the response model
3. Add `<Entity>Client` to the inheritance chain in `connectors/coingecko/client.py`
4. Nothing else changes — existing clients and notebooks are unaffected

## What Was Considered

- **Single monolithic class (`%run` notebook):** Replaced. Grew unbounded as endpoints were added,
  no separation between HTTP logic and entity logic, couldn't be imported as a module.
- **Plain functions per entity:** Rejected. API key and session would need to be passed into every
  function call. Verbose in notebooks. No shared connection pooling.
- **Composition (storing sub-clients as attributes):** Considered. Would look like
  `client.categories.get_categories()`. Rejected in favour of inheritance because it adds
  a navigation layer without benefit — `client.get_categories()` is simpler for notebook use.

## Consequences

- `CoinGeckoClient` is the only import notebooks need: `from connectors.coingecko import CoinGeckoClient`
- `CoinGeckoBase._get()` is the only method allowed to make HTTP calls — entity clients never call `requests` directly
- Rate limiting (`_RATE_LIMIT_SLEEP`) lives on the base class and applies to all entities
- The `connectors/` package is pure Python — no Spark dependency, testable locally
