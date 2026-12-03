# 003 — API Response Typing and Validation with Pydantic

**Status:** Accepted  
**Date:** 2026-12-03

## Context

CoinGecko API responses are raw dicts. Without typing:
- No IDE autocomplete on response fields
- Structural changes in the API (renamed field, new null) silently produce bad Delta rows
- Flattening of nested fields (e.g. `roi` dict) was done ad-hoc in notebooks — not reusable
- No clear contract between the API and the Spark layer

We needed a way to type responses, validate them at ingestion time, and cleanly convert
them to flat dicts for `spark.createDataFrame()`.

## Decision

Each entity in `connectors/coingecko/<entity>/models.py` defines a Pydantic `BaseModel`.
Validation runs inside the entity client, not in notebooks.

**Structure per entity:**
```python
class Category(BaseModel):
    id: str                              # non-optional — fail loudly if missing
    name: str                            # non-optional
    market_cap: Optional[float] = None   # all numerics are Optional — API can return null

    def to_record(self) -> dict:
        # returns a flat dict for spark.createDataFrame()
        # nested models (e.g. ROI) are flattened here
        # fields not useful for analytics (image URLs, sparklines) are excluded here
```

**Validation call site (entity client):**
```python
raw = self._get("coins/categories", {...})
return [Category.model_validate(item) for item in raw]  # validates every item
```

**Notebook usage:**
```python
categories = client.get_categories()                       # List[Category]
spark.createDataFrame([c.to_record() for c in categories]) # flat dicts, no manual handling
```

**Rules enforced by this decision:**
- `id` and `name` are always non-optional — validation will raise if they go missing
- All numeric fields (`market_cap`, `price`, etc.) are `Optional[float]` — API regularly omits them
- Nested objects (e.g. `roi`) get their own `BaseModel` subclass; flattened in `to_record()`
- `to_record()` excludes image URLs and sparkline arrays — not useful for Delta analytics
- Flattening logic never lives in notebooks

## What Was Considered

- **TypedDict:** Considered. Provides type hints but no runtime validation — bad data still reaches Spark silently.
- **dataclasses:** Considered. No runtime validation out of the box.
- **Manual dict parsing in notebooks:** Replaced. `flatten_coin()` in `notebooks/bronze/01_ingest.py`
  was removed in favour of `CoinMarket.to_record()`. Notebooks should not contain data-shaping logic.
- **Validating in the notebook instead of the client:** Rejected. Validation belongs at the boundary
  where data enters the system (the client), not at consumption time.

## Consequences

- A `pydantic>=2.0` dependency is required. Pre-installed on DBR 13+. For older runtimes: `%pip install pydantic>=2.0`
- `model_validate()` is Pydantic v2 syntax. Do not use `parse_obj()` (v1).
- If the API adds a new field, Pydantic ignores it by default — the model stays clean
- If the API removes a non-optional field (`id`, `name`), ingestion fails loudly at `model_validate()` — this is intentional
- When adding a new entity, always define its model before writing the client method
