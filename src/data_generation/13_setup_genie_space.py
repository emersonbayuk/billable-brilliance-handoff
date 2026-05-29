# Databricks notebook source
# MAGIC %md
# MAGIC # 13 - App Runtime Tables & Genie Space
# MAGIC
# MAGIC Final setup step. Creates:
# MAGIC
# MAGIC 1. `employees_reserved` — empty table the app writes team reservations into.
# MAGIC 2. `_app_config` — key/value table the app reads runtime config from
# MAGIC    (currently the generated Genie space id).
# MAGIC 3. A **Genie Space** over the demo tables (replicated from the reference space),
# MAGIC    whose id is written into `_app_config` so the app self-discovers it without a redeploy.
# MAGIC
# MAGIC Depends on notebook 07 (tables + comments exist).

# COMMAND ----------

dbutils.widgets.text("catalog", "financial_services")
dbutils.widgets.text("schema", "billable_brilliance")
dbutils.widgets.text("warehouse_id", "")
dbutils.widgets.text("genie_parent_path", "")
dbutils.widgets.text("app_service_principal", "")

CATALOG = dbutils.widgets.get("catalog")
SCHEMA = dbutils.widgets.get("schema")
WAREHOUSE_ID = dbutils.widgets.get("warehouse_id")
GENIE_PARENT_PATH = dbutils.widgets.get("genie_parent_path")
APP_SP = dbutils.widgets.get("app_service_principal")
CATALOG_SCHEMA = f"{CATALOG}.{SCHEMA}"

print(f"Target schema: {CATALOG_SCHEMA}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 1: Runtime tables

# COMMAND ----------

spark.sql(f"""
CREATE TABLE IF NOT EXISTS {CATALOG_SCHEMA}.employees_reserved (
    reservation_id  INT,
    employee_id     BIGINT,
    full_name       STRING,
    position        STRING,
    service_line    STRING,
    region          STRING,
    skills          ARRAY<STRING>,
    hourly_rate     DOUBLE,
    profit_margin   DOUBLE
) USING DELTA
""")

spark.sql(f"""
CREATE TABLE IF NOT EXISTS {CATALOG_SCHEMA}._app_config (
    key    STRING,
    value  STRING
) USING DELTA
""")
print("Runtime tables ready: employees_reserved, _app_config")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 1b: Grant the app service principal catalog access
# MAGIC
# MAGIC The bundle grants schema/volume privileges declaratively; catalog-level
# MAGIC `USE CATALOG` is granted here since the catalog is a prerequisite (not a
# MAGIC bundle resource). No-op if `app_service_principal` is not provided.

# COMMAND ----------

if APP_SP:
    spark.sql(f"GRANT USE CATALOG ON CATALOG {CATALOG} TO `{APP_SP}`")
    # Belt-and-suspenders: also grant schema/volume here so the app works even if
    # the bundle's declarative grants are removed.
    spark.sql(f"GRANT USE SCHEMA, SELECT, MODIFY ON SCHEMA {CATALOG_SCHEMA} TO `{APP_SP}`")
    spark.sql(f"GRANT READ VOLUME ON VOLUME {CATALOG_SCHEMA}.documents TO `{APP_SP}`")
    print(f"Granted catalog/schema/volume access to app SP {APP_SP}")
else:
    print("No app_service_principal provided; skipping grants.")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 2: Create the Genie Space from the bundled template

# COMMAND ----------

import json
import os
from databricks.sdk import WorkspaceClient

w = WorkspaceClient()

# Locate the template file deployed alongside this notebook.
notebook_path = dbutils.notebook.entry_point.getDbutils().notebook().getContext().notebookPath().get()
nb_dir = os.path.dirname(notebook_path)
template_fs_path = f"/Workspace{nb_dir}/genie_space_template.json"

with open(template_fs_path, "r", encoding="utf-8") as fh:
    template = json.load(fh)

serialized_space = template["serialized_space_template"].replace("__CATALOG_SCHEMA__", CATALOG_SCHEMA)

warehouse_id = WAREHOUSE_ID
if not warehouse_id:
    # Fall back to the first running/available SQL warehouse.
    whs = list(w.warehouses.list())
    warehouse_id = whs[0].id if whs else None
if not warehouse_id:
    raise RuntimeError("No warehouse_id provided and none found in the workspace.")

parent_path = GENIE_PARENT_PATH
if not parent_path:
    me = w.current_user.me().user_name
    parent_path = f"/Workspace/Users/{me}"

# Idempotency: if a space id is already recorded and still resolves, reuse it
# instead of creating a duplicate on re-run.
space_id = None
existing = spark.sql(
    f"SELECT value FROM {CATALOG_SCHEMA}._app_config WHERE key = 'genie_space_id'"
).collect()
if existing:
    candidate = existing[0][0]
    try:
        w.api_client.do("GET", f"/api/2.0/genie/spaces/{candidate}")
        space_id = candidate
        print(f"Reusing existing Genie Space: {space_id}")
    except Exception:
        print(f"Recorded space {candidate} no longer resolves; creating a new one.")

if not space_id:
    payload = {
        "title": template.get("title", "Billable Brilliance"),
        "description": template.get("description", ""),
        "parent_path": parent_path,
        "warehouse_id": warehouse_id,
        "serialized_space": serialized_space,
    }
    resp = w.api_client.do("POST", "/api/2.0/genie/spaces", body=payload)
    space_id = resp.get("space_id") or resp.get("id")
    print(f"Created Genie Space: {space_id}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 3: Persist the Genie space id for the app

# COMMAND ----------

if space_id:
    spark.sql(f"DELETE FROM {CATALOG_SCHEMA}._app_config WHERE key = 'genie_space_id'")
    spark.sql(f"INSERT INTO {CATALOG_SCHEMA}._app_config VALUES ('genie_space_id', '{space_id}')")
    print(f"Wrote genie_space_id={space_id} to {CATALOG_SCHEMA}._app_config")
    print("The app reads this automatically (no redeploy needed) when GENIE_SPACE_ID env is unset.")
else:
    print("WARNING: No space_id returned; check the API response above.")
