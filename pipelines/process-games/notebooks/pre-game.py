# Databricks notebook source
# MAGIC %pip install nflreadpy joblib google-cloud-firestore google-auth
# MAGIC %pip install /Volumes/workspace/default/libraries/utils-1.0.35-py3-none-any.whl

import utils.handlers.pre_game.ingest_bronze_data as ingest_bronze_data_handler
import utils.handlers.pre_game.assemble_silver_data as assemble_silver_data_handler
import utils.handlers.pre_game.assemble_gold_data as assemble_gold_data_handler
import utils.handlers.pre_game.run_inferences as run_inferences_handler

try:
    stage = dbutils.widgets.get("stage")
except Exception:
    stage = "all"

# COMMAND ----------
# Task 1: Load Bronze data
def load_bronze():
    # gather data from nflverse
    ingest_bronze_data_handler.run()

# Task 2: Assemble Silver data
def load_silver():
    # clean bronze data
    assemble_silver_data_handler.run()

# Task 3: Assemble Gold data
def load_gold():
    # finalize silver data
    assemble_gold_data_handler.run()

# Task 4: Run inferences on gold data
def run_inferences():
    # run model inferences on gold data
    run_inferences_handler.run()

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