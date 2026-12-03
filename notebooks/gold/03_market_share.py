# Databricks notebook source

# COMMAND ----------

# MAGIC %md
# MAGIC # Gold: Market Share by Category
# MAGIC Builds the analytics-ready table with market share %, volume share %, and category tiers.
# MAGIC
# MAGIC **Run order:** 3rd (after silver transform)
# MAGIC
# MAGIC **Table written:**
# MAGIC - `coingecko_gold.market_share_by_category`

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql.window import Window

spark.sql("CREATE DATABASE IF NOT EXISTS coingecko_gold")

# COMMAND ----------

df_categories = spark.table("coingecko_silver.categories")

total_market_cap = df_categories.agg(F.sum("market_cap_usd")).collect()[0][0]
total_volume     = df_categories.agg(F.sum("volume_24h_usd")).collect()[0][0]

print(f"Total tracked market cap : ${total_market_cap / 1e9:,.1f}B")
print(f"Total 24h volume         : ${total_volume / 1e9:,.1f}B")

# COMMAND ----------

rank_window = Window.orderBy(F.desc("market_cap_usd"))

df_gold = (
    df_categories
    .withColumn("market_cap_share_pct",
        F.round((F.col("market_cap_usd") / F.lit(total_market_cap)) * 100, 4))
    .withColumn("volume_share_pct",
        F.round((F.col("volume_24h_usd") / F.lit(total_volume)) * 100, 4))
    .withColumn("volume_to_mcap_ratio",
        F.round(F.col("volume_24h_usd") / F.col("market_cap_usd"), 6))
    .withColumn("category_rank",
        F.rank().over(rank_window))
    .withColumn("category_tier",
        F.when(F.col("market_cap_share_pct") >= 10, "Dominant")   # >10% of tracked market
         .when(F.col("market_cap_share_pct") >= 1,  "Major")      # 1-10%
         .when(F.col("market_cap_share_pct") >= 0.1, "Minor")     # 0.1-1%
         .otherwise("Niche"))                                       # <0.1%
    .select(
        "category_rank",
        "category_id",
        "category_name",
        "category_tier",
        "market_cap_usd",
        "market_cap_share_pct",
        "market_cap_change_24h_pct",
        "volume_24h_usd",
        "volume_share_pct",
        "volume_to_mcap_ratio",
        "source_updated_at",
        "_ingested_at"
    )
    .orderBy("category_rank")
)

(df_gold.write
    .format("delta")
    .mode("overwrite")
    .option("overwriteSchema", "true")
    .saveAsTable("coingecko_gold.market_share_by_category"))

print(f"coingecko_gold.market_share_by_category: {df_gold.count()} rows")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Preview: Top 20 Categories

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT
# MAGIC   category_rank,
# MAGIC   category_name,
# MAGIC   category_tier,
# MAGIC   ROUND(market_cap_usd / 1e9, 2)  AS market_cap_b,
# MAGIC   market_cap_share_pct            AS share_pct,
# MAGIC   market_cap_change_24h_pct       AS change_24h_pct,
# MAGIC   ROUND(volume_24h_usd / 1e9, 2)  AS volume_24h_b,
# MAGIC   ROUND(volume_to_mcap_ratio, 4)  AS vol_to_mcap
# MAGIC FROM coingecko_gold.market_share_by_category
# MAGIC ORDER BY category_rank
# MAGIC LIMIT 20

# COMMAND ----------

# MAGIC %md
# MAGIC ## Tier Breakdown

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT
# MAGIC   category_tier,
# MAGIC   COUNT(*)                             AS num_categories,
# MAGIC   ROUND(SUM(market_cap_usd) / 1e9, 2) AS total_market_cap_b,
# MAGIC   ROUND(SUM(market_cap_share_pct), 2)  AS combined_share_pct
# MAGIC FROM coingecko_gold.market_share_by_category
# MAGIC GROUP BY category_tier
# MAGIC ORDER BY total_market_cap_b DESC
