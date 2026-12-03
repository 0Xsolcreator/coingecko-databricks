# 001 — Medallion Architecture (Bronze / Silver / Gold)

**Status:** Accepted  
**Date:** 2026-12-03

## Context

We needed a storage and pipeline structure for ingesting CoinGecko API data into Databricks
and building multiple analytics use cases on top of it. The design had to:
- Allow raw data to be reused across different analyses without re-fetching from the API
- Support data quality enforcement before analytics runs
- Be extensible — adding a new analysis should not require changing ingestion
- Work within Databricks Community Edition (no Unity Catalog, no orchestrator)

The user has a Palantir Foundry background, where datasets and transforms are the core primitives.
Medallion is the Databricks-native equivalent of that mental model.

## Decision

Adopt a three-layer medallion architecture:

**Bronze (`coingecko_bronze.*`)** — Raw API responses landed as-is into Delta tables.
Append-only. Every ingestion run adds rows with `_ingested_at` and `_batch_id`.
No transformation. Schema evolution allowed via `mergeSchema=true`.

**Silver (`coingecko_silver.*`)** — Latest snapshot per entity, cleaned and typed.
Rebuilt via overwrite on each run. Deduplication uses a window function keyed on
`_ingested_at` descending to pick the most recent bronze record per entity ID.

**Gold (`coingecko_gold.*`)** — One table per analysis use case. Built from silver.
Contains aggregations, derived metrics, and business-level labels. Rebuilt on each run.

## What Was Considered

- **Single flat table per entity:** Rejected — no separation between raw and clean, bad data
  reaches analytics silently, can't reprocess historical data without re-fetching the API.
- **Direct API → Gold:** Rejected — no reusability, every new use case re-fetches the same data,
  no audit trail of what was ingested.
- **Delta Live Tables (DLT):** Rejected — not available on Community Edition.

## Consequences

- Raw data is always preserved in bronze — reprocessing silver/gold never requires an API call
- A new analysis use case only needs a new gold notebook; bronze and silver are already there
- Silver is always a clean latest-state snapshot, not a history — time-series analysis must use bronze directly
- Each layer has its own Databricks database: `coingecko_bronze`, `coingecko_silver`, `coingecko_gold`
- Run order is strict: bronze → silver → gold → analysis
