# Databricks notebook source
# MAGIC %pip install nflreadpy joblib google-cloud-firestore google-auth
# MAGIC %pip install /Volumes/workspace/default/libraries/utils-1.0.6-py3-none-any.whl

import utils.handlers.pre_game as handlers

try:
    stage = dbutils.widgets.get("stage")
except Exception:
    stage = "all"

# COMMAND ----------
# Task 1: Load Bronze data
def load_bronze():
    # gather data from nflverse
    handlers.ingest_bronze_data()

# Task 2: Assemble Silver data
def load_silver():
    # clean bronze data
    handlers.assemble_silver_data()

# Task 3: Assemble Gold data
def load_gold():
    # finalize silver data
    handlers.assemble_gold_data()

# Task 4: Run inferences on gold data
def run_inferences():
    # run model inferences on gold data
    handlers.run_inferences()

if stage == "bronze":
    load_bronze()
elif stage == "silver":
    load_silver()
elif stage == "gold":
    load_gold()
elif stage == "infer":
    run_inferences()
else:
    raise ValueError(f"Unknown stage: {stage}")