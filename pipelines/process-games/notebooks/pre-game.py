# Databricks notebook source
# MAGIC %pip install nflreadpy joblib google-cloud-firestore google-auth
# MAGIC %pip install /Volumes/workspace/default/libraries/utils-1.0.0-py3-none-any.whl

try:
    stage = dbutils.widgets.get("stage")
except Exception:
    stage = "all"

# COMMAND ----------
# Task 1: Load Bronze data
def load_bronze():
    # gather data from nflverse
    pass 

# Task 2: Assemble Silver data
def load_silver():
    # clean bronze data
    pass

# Task 3: Assemble Gold data
def load_gold():
    # finalize silver data
    pass

# Task 4: Run inferences on gold data
def run_inferences():
    # run model inferences on gold data
    pass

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