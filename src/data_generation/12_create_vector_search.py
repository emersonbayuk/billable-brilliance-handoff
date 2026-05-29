# Databricks notebook source
# MAGIC %md
# MAGIC # 12 - Create Vector Search Endpoint & Indexes
# MAGIC
# MAGIC Creates (idempotently) the Vector Search endpoint and the two delta-sync
# MAGIC indexes the app/data model use:
# MAGIC
# MAGIC - `employees_vsi`  ← source `employees`,  embed col `skills_embed`, PK `employee_id`
# MAGIC - `documents_vsi`  ← source `documents_cfo`, embed col `content`, PK `document_id`
# MAGIC
# MAGIC Both use managed embeddings via the `databricks-gte-large-en` Foundation Model
# MAGIC embedding endpoint and `TRIGGERED` sync. Depends on notebook 00 (seed data).

# COMMAND ----------

# MAGIC %pip install databricks-vectorsearch
# MAGIC dbutils.library.restartPython()

# COMMAND ----------

dbutils.widgets.text("catalog", "financial_services")
dbutils.widgets.text("schema", "billable_brilliance")
dbutils.widgets.text("vs_endpoint", "one-env-shared-endpoint-0")
dbutils.widgets.text("embedding_model", "databricks-gte-large-en")
dbutils.widgets.text("app_service_principal", "")

CATALOG = dbutils.widgets.get("catalog")
SCHEMA = dbutils.widgets.get("schema")
VS_ENDPOINT = dbutils.widgets.get("vs_endpoint")
EMBEDDING_MODEL = dbutils.widgets.get("embedding_model")
APP_SP = dbutils.widgets.get("app_service_principal")

EMPLOYEES_TABLE = f"{CATALOG}.{SCHEMA}.employees"
DOCUMENTS_TABLE = f"{CATALOG}.{SCHEMA}.documents_cfo"
EMPLOYEES_INDEX = f"{CATALOG}.{SCHEMA}.employees_vsi"
DOCUMENTS_INDEX = f"{CATALOG}.{SCHEMA}.documents_vsi"

print(f"Endpoint: {VS_ENDPOINT}")
print(f"Employees index: {EMPLOYEES_INDEX}  (source {EMPLOYEES_TABLE})")
print(f"Documents index: {DOCUMENTS_INDEX}  (source {DOCUMENTS_TABLE})")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 1: Enable Change Data Feed on source tables (required for delta sync)

# COMMAND ----------

spark.sql(f"ALTER TABLE {EMPLOYEES_TABLE} SET TBLPROPERTIES (delta.enableChangeDataFeed = true)")
spark.sql(f"ALTER TABLE {DOCUMENTS_TABLE} SET TBLPROPERTIES (delta.enableChangeDataFeed = true)")
print("Change Data Feed enabled on source tables.")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 2: Ensure the Vector Search endpoint exists

# COMMAND ----------

from databricks.vector_search.client import VectorSearchClient

vsc = VectorSearchClient(disable_notice=True)

existing = [e["name"] for e in vsc.list_endpoints().get("endpoints", [])]
if VS_ENDPOINT not in existing:
    print(f"Creating Vector Search endpoint '{VS_ENDPOINT}' (STANDARD) — this can take several minutes...")
    vsc.create_endpoint_and_wait(name=VS_ENDPOINT, endpoint_type="STANDARD")
    print("Endpoint ready.")
else:
    print(f"Endpoint '{VS_ENDPOINT}' already exists.")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 3: Create or sync the delta-sync indexes (idempotent)

# COMMAND ----------

def upsert_index(index_name, source_table, primary_key, embed_col):
    try:
        idx = vsc.get_index(endpoint_name=VS_ENDPOINT, index_name=index_name)
        print(f"Index {index_name} exists — triggering sync.")
        idx.sync()
    except Exception:
        print(f"Creating index {index_name} ...")
        vsc.create_delta_sync_index_and_wait(
            endpoint_name=VS_ENDPOINT,
            index_name=index_name,
            source_table_name=source_table,
            pipeline_type="TRIGGERED",
            primary_key=primary_key,
            embedding_source_column=embed_col,
            embedding_model_endpoint_name=EMBEDDING_MODEL,
        )
        print(f"Index {index_name} created and synced.")

upsert_index(EMPLOYEES_INDEX, EMPLOYEES_TABLE, "employee_id", "skills_embed")
upsert_index(DOCUMENTS_INDEX, DOCUMENTS_TABLE, "document_id", "content")

print("Vector Search setup complete.")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 4: Grant the app service principal SELECT on the indexes
# MAGIC
# MAGIC Vector Search indexes are Unity Catalog securables; the app's service
# MAGIC principal needs `SELECT` on each index to run similarity searches. No-op if
# MAGIC `app_service_principal` is not provided.

# COMMAND ----------

if APP_SP:
    for index_name in (EMPLOYEES_INDEX, DOCUMENTS_INDEX):
        spark.sql(f"GRANT SELECT ON TABLE {index_name} TO `{APP_SP}`")
        print(f"Granted SELECT on {index_name} to app SP {APP_SP}")
else:
    print("No app_service_principal provided; skipping index grants.")
