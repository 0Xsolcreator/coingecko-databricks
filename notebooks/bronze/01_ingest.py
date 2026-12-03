# Databricks notebook source

# COMMAND ----------

# MAGIC %md
# MAGIC # Bronze: Raw CoinGecko Ingestion
# MAGIC Fetches raw API responses and lands them into Delta tables with zero transformation.
# MAGIC
# MAGIC **Run order:** 1st
# MAGIC
# MAGIC **Tables written:**
# MAGIC - `coingecko_bronze.categories`
# MAGIC - `coingecko_bronze.coins_markets`

# COMMAND ----------

dbutils.widgets.text("api_key", "", "CoinGecko API Key")

# COMMAND ----------

# MAGIC %run ../utils/setup_path

# COMMAND ----------

from pyspark.sql.functions import current_timestamp, lit
from datetime import datetime, timezone
from connectors.coingecko import CoinGeckoClient

api_key = dbutils.widgets.get("api_key")
if not api_key:
    raise ValueError("CoinGecko API key is required. Set it in the widget above.")

client = CoinGeckoClient(api_key)
batch_id = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
print(f"Batch ID: {batch_id}")

# COMMAND ----------

spark.sql("CREATE DATABASE IF NOT EXISTS coingecko_bronze")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Categories

# COMMAND ----------

categories_raw = client.get_categories()
print(f"Fetched {len(categories_raw)} categories")

df_categories = (
    spark.createDataFrame(categories_raw)
    .withColumn("_ingested_at", current_timestamp())
    .withColumn("_batch_id", lit(batch_id))
)

(df_categories.write
    .format("delta")
    .mode("append")
    .option("mergeSchema", "true")
    .saveAsTable("coingecko_bronze.categories"))

print(f"Written {df_categories.count()} rows → coingecko_bronze.categories")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Coins Markets (Top 500)

# COMMAND ----------

coins_raw = client.get_top_coins(n=500)
print(f"Fetched {len(coins_raw)} coins")

def flatten_coin(coin: dict) -> dict:
    flat = {k: v for k, v in coin.items() if k != "roi"}
    roi = coin.get("roi") or {}
    flat["roi_times"]      = roi.get("times")
    flat["roi_currency"]   = roi.get("currency")
    flat["roi_percentage"] = roi.get("percentage")
    return flat

df_coins = (
    spark.createDataFrame([flatten_coin(c) for c in coins_raw])
    .withColumn("_ingested_at", current_timestamp())
    .withColumn("_batch_id", lit(batch_id))
)

(df_coins.write
    .format("delta")
    .mode("append")
    .option("mergeSchema", "true")
    .saveAsTable("coingecko_bronze.coins_markets"))

print(f"Written {df_coins.count()} rows → coingecko_bronze.coins_markets")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Verify

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT 'categories'   AS table_name, COUNT(*) AS rows, MAX(_ingested_at) AS latest_ingest FROM coingecko_bronze.categories
# MAGIC UNION ALL
# MAGIC SELECT 'coins_markets', COUNT(*), MAX(_ingested_at) FROM coingecko_bronze.coins_markets
