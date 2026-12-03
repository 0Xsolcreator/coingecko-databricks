# Databricks notebook source

# COMMAND ----------

# MAGIC %md
# MAGIC ## Path Setup Utility
# MAGIC Adds the repo root to `sys.path` so notebooks can import from `connectors/`.
# MAGIC Always `%run` this before any `from connectors...` import.

# COMMAND ----------

import sys

try:
    ctx = dbutils.notebook.entry_point.getDbutils().notebook().getContext()
    nb_path = ctx.notebookPath().get()
    # nb_path: /Repos/<email>/<repo-name>/... — repo root is the first 4 path segments
    repo_root = "/Workspace" + "/".join(nb_path.split("/")[:4])
    if repo_root not in sys.path:
        sys.path.insert(0, repo_root)
    print(f"Repo root on path: {repo_root}")
except NameError:
    # Local development — repo root is managed externally (e.g. PYTHONPATH or IDE config)
    pass
