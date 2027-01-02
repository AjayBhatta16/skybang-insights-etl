import json
import pandas as pd

from google.oauth2 import service_account
from google.cloud import firestore
from pyspark.dbutils import DBUtils
from pyspark.sql import SparkSession

spark = SparkSession.builder.getOrCreate()
dbutils = DBUtils(spark)

# Retrieve credentials & Project ID from Databricks secrets
sa_json = dbutils.secrets.get(scope="gcp", key="firestore-sa-json")
sa_info = json.loads(sa_json)

project_id = dbutils.secrets.get(scope="gcp", key="project-name")

credentials = service_account.Credentials.from_service_account_info(sa_info)
db = firestore.Client(project=project_id, credentials=credentials)

# functions
def get_collection_list():
    collections = db.collections()
    collection_list = [collection.id for collection in collections]
    return collection_list

def get_collection_docs(collection):
    records = []
    for doc in db.collection(collection).stream():
        record = doc.to_dict() or {}
        record["id"] = doc.id
        records.append(record)

    return pd.DataFrame(records)

def batch_create(df, collection):
    batch = db.batch()

    for i, row in df.iterrows():
        doc_ref = db.collection(collection).document()
        batch.set(doc_ref, row.to_dict())

    batch.commit()

def batch_update(df: pd.DataFrame, collection: str, key_field: str):
    col_ref = db.collection(collection)
    data_cols = [c for c in df.columns if c != key_field]

    batch = db.batch()
    for _, row in df.iterrows():
        key_value = str(row[key_field])
        payload = {
            col: row[col].item() if hasattr(row[col], "item") else row[col]
            for col in data_cols
            if not pd.isna(row[col])
        }
        if not payload:
            continue

        for doc in col_ref.where(key_field, "==", key_value).stream():
            batch.set(doc.reference, payload, merge=True)

    batch.commit()

def update_one(collection, doc_id, data):
    doc_ref = db.collection(collection).document(doc_id)
    doc_ref.update(data)

def refresh_collection(collection, dummy_key, dummy_value):
    docs = db.collection(collection).stream()
    for doc in docs:
        kv = doc.to_dict()

        if dummy_key in kv and kv[dummy_key] == dummy_value:
            continue

        doc.reference.delete()