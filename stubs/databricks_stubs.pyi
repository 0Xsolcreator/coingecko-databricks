"""
Type stubs for Databricks globals (spark, dbutils, display).
These are injected by the Databricks runtime — they don't exist locally.
This file tells your IDE what they look like so it stops complaining.
"""

from pyspark.sql import SparkSession, DataFrame

spark: SparkSession

class _Widgets:
    def text(self, name: str, default: str, label: str = ...) -> None: ...
    def get(self, name: str) -> str: ...
    def dropdown(self, name: str, default: str, choices: list, label: str = ...) -> None: ...

class _Notebook:
    def exit(self, value: str) -> None: ...

class _NotebookEntry:
    def getDbutils(self) -> "_DbutilsNotebook": ...

class _DbutilsNotebook:
    def notebook(self) -> "_NotebookContext": ...

class _NotebookContext:
    def getContext(self) -> "_Context": ...

class _Context:
    def notebookPath(self) -> "_Value": ...

class _Value:
    def get(self) -> str: ...

class _DBUtils:
    widgets: _Widgets
    notebook: _Notebook

dbutils: _DBUtils

def display(df: DataFrame | object) -> None: ...
