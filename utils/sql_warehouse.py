import pandas as pd
from pyspark.sql import SparkSession

spark = SparkSession.builder.getOrCreate()

def save_table_to_warehouse(df: pd.DataFrame, table_name: str):
    df.to_csv(f'/tmp/{table_name}.csv', index=False)
    spark.createDataFrame(df).write.mode("overwrite").saveAsTable(table_name)

def read_df_from_warehouse(table_name):
  return spark.read.table(table_name).toPandas()