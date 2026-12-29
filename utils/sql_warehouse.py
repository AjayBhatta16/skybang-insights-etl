import pandas as pd
from pyspark.sql import SparkSession

spark = SparkSession.builder.getOrCreate()

def replace_warehouse_table(df: pd.DataFrame, table_name: str):
    df.to_csv(f'/tmp/{table_name}.csv', index=False)
    spark.createDataFrame(df).write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(table_name)

def read_df_from_warehouse(table_name):
  return spark.read.table(table_name).toPandas()

def replace_items_in_warehouse_table(df: pd.DataFrame, table_name: str, key_field: str):
    # Deduplicate on key_field, keeping last occurrence
    df = df.drop_duplicates(subset=[key_field], keep="last")

    # Write to a temp view, then use MERGE for atomic replace
    temp_view = f"_tmp_{table_name.replace('.', '_')}"
    spark_df = spark.createDataFrame(df)
    spark_df.createOrReplaceTempView(temp_view)

    columns = list(df.columns)
    update_set = ", ".join(f"t.{c} = s.{c}" for c in columns if c != key_field)
    insert_cols = ", ".join(columns)
    insert_vals = ", ".join(f"s.{c}" for c in columns)

    spark.sql(f"""
        MERGE INTO {table_name} AS t
        USING {temp_view} AS s
        ON t.{key_field} = s.{key_field}
        WHEN MATCHED THEN UPDATE SET {update_set}
        WHEN NOT MATCHED THEN INSERT ({insert_cols}) VALUES ({insert_vals})
    """)

    spark.catalog.dropTempView(temp_view)

def append_to_warehouse_table(df: pd.DataFrame, table_name: str):
    df.to_csv(f'/tmp/{table_name}.csv', index=False)
    spark.createDataFrame(df).write.mode("append").option("mergeSchema", "true").saveAsTable(table_name)