# Databricks notebook source

# COMMAND ----------

# MAGIC %md
# MAGIC # Silver: Clean & Type
# MAGIC Reads the latest snapshot from bronze, enforces schema, casts types, and drops noise.
# MAGIC
# MAGIC **Run order:** 2nd (after bronze ingest)
# MAGIC
# MAGIC **Tables written:**
# MAGIC - `coingecko_silver.categories`
# MAGIC - `coingecko_silver.coins_markets`

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql.window import Window

spark.sql("CREATE DATABASE IF NOT EXISTS coingecko_silver")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Silver Categories

# COMMAND ----------

# Pick the latest ingested record per category (bronze is append-only, may have duplicates)
window_latest = Window.partitionBy("id").orderBy(F.desc("_ingested_at"))

df_silver_categories = (
    spark.table("coingecko_bronze.categories")
    .withColumn("_rn", F.row_number().over(window_latest))
    .filter("_rn = 1")
    .drop("_rn", "_batch_id", "top_3_coins", "top_3_coins_id")  # drop image URLs and arrays
    .select(
        F.col("id").cast("string").alias("category_id"),
        F.col("name").cast("string").alias("category_name"),
        F.col("market_cap").cast("double").alias("market_cap_usd"),
        F.col("market_cap_change_24h").cast("double").alias("market_cap_change_24h_pct"),
        F.col("volume_24h").cast("double").alias("volume_24h_usd"),
        F.col("content").cast("string").alias("description"),
        F.col("updated_at").cast("string").alias("source_updated_at"),
        F.col("_ingested_at")
    )
    .filter(F.col("category_id").isNotNull())
    .filter(F.col("market_cap_usd") > 0)
)

(df_silver_categories.write
    .format("delta")
    .mode("overwrite")
    .option("overwriteSchema", "true")
    .saveAsTable("coingecko_silver.categories"))

print(f"coingecko_silver.categories: {df_silver_categories.count()} rows")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Silver Coins Markets

# COMMAND ----------

window_coins = Window.partitionBy("id").orderBy(F.desc("_ingested_at"))

df_silver_coins = (
    spark.table("coingecko_bronze.coins_markets")
    .withColumn("_rn", F.row_number().over(window_coins))
    .filter("_rn = 1")
    .drop("_rn", "_batch_id", "image")
    .select(
        F.col("id").cast("string").alias("coin_id"),
        F.col("symbol").cast("string").alias("symbol"),
        F.col("name").cast("string").alias("name"),
        F.col("current_price").cast("double").alias("price_usd"),
        F.col("market_cap").cast("double").alias("market_cap_usd"),
        F.col("market_cap_rank").cast("integer").alias("market_cap_rank"),
        F.col("fully_diluted_valuation").cast("double").alias("fdv_usd"),
        F.col("total_volume").cast("double").alias("volume_24h_usd"),
        F.col("high_24h").cast("double").alias("high_24h_usd"),
        F.col("low_24h").cast("double").alias("low_24h_usd"),
        F.col("price_change_percentage_1h_in_currency").cast("double").alias("price_change_1h_pct"),
        F.col("price_change_percentage_24h").cast("double").alias("price_change_24h_pct"),
        F.col("price_change_percentage_7d_in_currency").cast("double").alias("price_change_7d_pct"),
        F.col("price_change_percentage_30d_in_currency").cast("double").alias("price_change_30d_pct"),
        F.col("market_cap_change_percentage_24h").cast("double").alias("mcap_change_24h_pct"),
        F.col("circulating_supply").cast("double").alias("circulating_supply"),
        F.col("total_supply").cast("double").alias("total_supply"),
        F.col("max_supply").cast("double").alias("max_supply"),
        F.col("ath").cast("double").alias("ath_usd"),
        F.col("ath_change_percentage").cast("double").alias("ath_change_pct"),
        F.to_timestamp(F.col("ath_date")).alias("ath_date"),
        F.col("atl").cast("double").alias("atl_usd"),
        F.col("atl_change_percentage").cast("double").alias("atl_change_pct"),
        F.to_timestamp(F.col("atl_date")).alias("atl_date"),
        F.col("roi_times").cast("double").alias("roi_times"),
        F.col("roi_currency").cast("string").alias("roi_currency"),
        F.col("roi_percentage").cast("double").alias("roi_percentage"),
        F.to_timestamp(F.col("last_updated")).alias("last_updated"),
        F.col("_ingested_at")
    )
    .filter(F.col("coin_id").isNotNull())
)

(df_silver_coins.write
    .format("delta")
    .mode("overwrite")
    .option("overwriteSchema", "true")
    .saveAsTable("coingecko_silver.coins_markets"))

print(f"coingecko_silver.coins_markets: {df_silver_coins.count()} rows")

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT category_id, category_name, ROUND(market_cap_usd / 1e9, 2) AS market_cap_b, volume_24h_usd, market_cap_change_24h_pct
# MAGIC FROM coingecko_silver.categories
# MAGIC ORDER BY market_cap_usd DESC
# MAGIC LIMIT 10
