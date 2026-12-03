# Databricks notebook source

# COMMAND ----------

# MAGIC %md
# MAGIC # Analysis: Crypto Market Share by Category
# MAGIC
# MAGIC Explores which sectors dominate the crypto market, how their share has shifted,
# MAGIC and which categories show high trading activity relative to their size.
# MAGIC
# MAGIC **Run order:** 4th (after gold layer)

# COMMAND ----------

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd

df_gold = spark.table("coingecko_gold.market_share_by_category")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Full Table — Interactive (use the chart icon to switch views)

# COMMAND ----------

display(df_gold)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Top 10 Categories by Market Cap

# COMMAND ----------

top10 = df_gold.limit(10).toPandas()
top10["market_cap_b"] = top10["market_cap_usd"] / 1e9

fig, ax = plt.subplots(figsize=(12, 6))
bars = ax.barh(top10["category_name"][::-1], top10["market_cap_b"][::-1], color="#4C9BE8")
ax.set_xlabel("Market Cap (USD Billions)")
ax.set_title("Top 10 Crypto Categories by Market Cap", fontsize=14, fontweight="bold")
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}B"))

for bar, val in zip(bars, top10["market_cap_b"][::-1]):
    ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2,
            f"${val:,.1f}B", va="center", fontsize=9)

plt.tight_layout()
display(fig)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Market Share Distribution (Dominant + Major categories)

# COMMAND ----------

major = df_gold.filter("category_tier IN ('Dominant', 'Major')").toPandas()
others_share = 100 - major["market_cap_share_pct"].sum()

labels = list(major["category_name"]) + ["All Others"]
sizes  = list(major["market_cap_share_pct"]) + [others_share]

fig, ax = plt.subplots(figsize=(10, 10))
wedges, texts, autotexts = ax.pie(
    sizes, labels=labels, autopct="%1.1f%%",
    startangle=140, pctdistance=0.82,
    textprops={"fontsize": 9}
)
ax.set_title("Crypto Market Share by Category", fontsize=14, fontweight="bold")
plt.tight_layout()
display(fig)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Volume-to-Market-Cap Ratio — which categories are most actively traded?
# MAGIC A high ratio means traders are moving a lot relative to the category's size (high activity / speculation).

# COMMAND ----------

top20 = df_gold.limit(20).toPandas()

fig, ax = plt.subplots(figsize=(12, 7))
colors = ["#E84C4C" if r > 0.1 else "#4C9BE8" for r in top20["volume_to_mcap_ratio"]]
ax.barh(top20["category_name"][::-1], top20["volume_to_mcap_ratio"][::-1], color=colors[::-1])
ax.set_xlabel("Volume / Market Cap Ratio")
ax.set_title("Trading Activity Ratio by Category (Top 20)", fontsize=14, fontweight="bold")
ax.axvline(x=0.1, color="gray", linestyle="--", linewidth=1, label="0.1 threshold")
ax.legend()
plt.tight_layout()
display(fig)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. 24h Gainers vs Losers by Category

# COMMAND ----------

change_df = df_gold.select("category_name", "market_cap_change_24h_pct", "market_cap_share_pct") \
                   .filter("market_cap_change_24h_pct IS NOT NULL") \
                   .orderBy("market_cap_change_24h_pct") \
                   .limit(30).toPandas()

colors = ["#2ECC71" if v >= 0 else "#E84C4C" for v in change_df["market_cap_change_24h_pct"]]

fig, ax = plt.subplots(figsize=(12, 10))
ax.barh(change_df["category_name"], change_df["market_cap_change_24h_pct"], color=colors)
ax.axvline(x=0, color="black", linewidth=0.8)
ax.set_xlabel("Market Cap Change 24h (%)")
ax.set_title("Category Market Cap Change — Last 24 Hours", fontsize=14, fontweight="bold")
plt.tight_layout()
display(fig)
