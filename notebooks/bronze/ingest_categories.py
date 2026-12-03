# Databricks notebook source

# COMMAND ----------

# MAGIC %md
# MAGIC # Bronze: Ingest Categories
# MAGIC Fetches all CoinGecko categories with market cap and volume and lands them raw into Delta.
# MAGIC
# MAGIC **Schedule:** Daily (categories don't change frequently)
# MAGIC
# MAGIC **Table written:** `coingecko_bronze.categories`

# COMMAND ----------

dbutils.widgets.text("api_key", "", "CoinGecko API Key (overrides env var)")

# COMMAND ----------

# MAGIC %run ../utils/setup_path

# COMMAND ----------

import os
import json
import pandas as pd
from pyspark.sql.functions import current_timestamp, lit
from datetime import datetime, timezone
from connectors.coingecko import CoinGeckoClient

def _load_api_key() -> str:
    # 1. Widget — manual override for ad-hoc runs
    widget_val = dbutils.widgets.get("api_key")
    if widget_val:
        return widget_val
    # 2. Workspace home secrets file — /Workspace/Users/<email>/.coingecko/secrets.json
    #    Created once via: os.makedirs + open(..., "w") in any notebook cell
    #    Outside the git repo — no commit risk
    try:
        ctx = dbutils.notebook.entry_point.getDbutils().notebook().getContext()
        username = ctx.userName().get()
        secrets_path = f"/Workspace/Users/{username}/.coingecko/secrets.json"
        with open(secrets_path) as f:
            return json.load(f)["COINGECKO_API_KEY"]
    except Exception:
        pass
    # 3. Env var — available on paid tier via cluster config
    env_val = os.environ.get("COINGECKO_API_KEY")
    if env_val:
        return env_val
    raise ValueError(
        "API key not found. Either:\n"
        "  - Enter it in the widget above, or\n"
        "  - Run the setup cell to create /Workspace/Users/<you>/.coingecko/secrets.json"
    )

api_key = _load_api_key()

client = CoinGeckoClient(api_key)
batch_id = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

# COMMAND ----------

spark.sql("CREATE DATABASE IF NOT EXISTS coingecko_bronze")

# COMMAND ----------

categories = client.get_categories()
print(f"Fetched {len(categories)} categories")

df = (
    spark.createDataFrame(pd.DataFrame([c.to_record() for c in categories]))
    .withColumn("_ingested_at", current_timestamp())
    .withColumn("_batch_id", lit(batch_id))
)

(df.write
    .format("delta")
    .mode("append")
    .option("mergeSchema", "true")
    .saveAsTable("coingecko_bronze.categories"))

print(f"Written {df.count()} rows → coingecko_bronze.categories")

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT COUNT(*) AS rows, MAX(_ingested_at) AS latest_ingest
# MAGIC FROM coingecko_bronze.categories
