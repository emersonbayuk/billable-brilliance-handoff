# Databricks notebook source
# MAGIC %md
# MAGIC # 00 - Load Seed Data
# MAGIC
# MAGIC Recreates the finished demo tables deterministically from the snapshot shipped
# MAGIC in `seed_data/` (DDL with comments + NDJSON rows). This replaces the original
# MAGIC 01-11 generation pipeline for handoff: no base-table prerequisite and no LLM
# MAGIC dependency. Notebooks 01-11 remain in the repo as reference for how the data was
# MAGIC originally produced.
# MAGIC
# MAGIC Tables loaded: employees, employees_cfo, rfp_extract_structured(_cfo),
# MAGIC projects_cfo, project_staffing_cfo, monthly_metrics_cfo,
# MAGIC sold_projects_monthly_cfo, skill_demand_supply_cfo, documents_cfo.

# COMMAND ----------

dbutils.widgets.text("catalog", "financial_services")
dbutils.widgets.text("schema", "billable_brilliance")
CATALOG = dbutils.widgets.get("catalog")
SCHEMA = dbutils.widgets.get("schema")
CATALOG_SCHEMA = f"{CATALOG}.{SCHEMA}"
PLACEHOLDER = "__CATALOG_SCHEMA__"
print(f"Loading seed data into {CATALOG_SCHEMA}")

# COMMAND ----------

import os

notebook_path = dbutils.notebook.entry_point.getDbutils().notebook().getContext().notebookPath().get()
seed_dir = f"/Workspace{os.path.dirname(notebook_path)}/seed_data"
print("Seed directory:", seed_dir)

tables = sorted(f[:-len(".create.sql")] for f in os.listdir(seed_dir) if f.endswith(".create.sql"))
print("Tables to load:", tables)

# COMMAND ----------

# Stage NDJSON into the UC Volume so Spark can read it on serverless compute
# (spark.read.json from a Volume path; this also lets Spark's JSON parser apply
# the captured schema, handling dates/arrays correctly).
import shutil

stage_dir = f"/Volumes/{CATALOG}/{SCHEMA}/documents/_seed_tmp"
dbutils.fs.mkdirs(stage_dir)

for t in tables:
    full = f"{CATALOG_SCHEMA}.{t}"
    ddl = open(f"{seed_dir}/{t}.create.sql").read().replace(PLACEHOLDER, CATALOG_SCHEMA)

    # Recreate the table from its captured DDL (preserves types + Genie comments).
    spark.sql(f"DROP TABLE IF EXISTS {full}")
    spark.sql(ddl)

    # Stage this table's NDJSON into the volume, then load with the table schema.
    src = f"{seed_dir}/{t}.ndjson"
    dst = f"{stage_dir}/{t}.ndjson"
    shutil.copyfile(src, dst)

    with open(src) as fh:
        has_rows = any(ln.strip() for ln in fh)

    if has_rows:
        schema = spark.table(full).schema
        df = spark.read.schema(schema).json(dst)
        df.write.mode("append").insertInto(full)

    count = spark.table(full).count()
    print(f"  {t:30} loaded {count} rows")

# Clean up staging files.
try:
    dbutils.fs.rm(stage_dir, recurse=True)
except Exception as e:
    print(f"(could not remove staging dir {stage_dir}: {e})")

print("Seed data load complete.")
