# Databricks notebook source
# MAGIC %md
# MAGIC # 09 - Sync RCC Employees to Base `employees` Table
# MAGIC
# MAGIC Copies the 38 RCC employees (IDs 1001-1038) from `employees_cfo` into the base
# MAGIC `employees` table so they appear in the `employees_vsi` Vector Search Index.
# MAGIC
# MAGIC **Source:** `financial_services.billable_brilliance.employees_cfo` (IDs >= 1001)
# MAGIC **Target:** `financial_services.billable_brilliance.employees`
# MAGIC
# MAGIC **Column mapping:**
# MAGIC - `employees_cfo` has 20 columns; `employees` has 12 columns
# MAGIC - Direct mappings: employee_id, full_name, position, service_line, location, region, skills, hourly_rate
# MAGIC - Derived: `available` ← from `is_available`, `biography` ← generated, `skills_embed` ← from skills array, `profit_margin` ← from rates
# MAGIC
# MAGIC **Also normalizes profit margins** for the existing 96 employees to realistic ranges aligned
# MAGIC with the RCC demo data (Principals 10-22%, Associates 45-60%).
# MAGIC
# MAGIC **Run this once** on a cluster in e2-demo-west. The VSI will need to be re-synced after this.

# COMMAND ----------

dbutils.widgets.text("catalog", "financial_services")
dbutils.widgets.text("schema", "billable_brilliance")
CATALOG = dbutils.widgets.get("catalog")
SCHEMA = dbutils.widgets.get("schema")
SOURCE_TABLE = f"{CATALOG}.{SCHEMA}.employees_cfo"
TARGET_TABLE = f"{CATALOG}.{SCHEMA}.employees"

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 1: Preview — which employees need to be synced?

# COMMAND ----------

preview_df = spark.sql(f"""
SELECT
    src.employee_id,
    src.full_name,
    src.position,
    src.service_line,
    src.location,
    src.region,
    src.skills,
    src.billing_rate,
    src.cost_rate,
    src.is_available
FROM {SOURCE_TABLE} src
LEFT JOIN {TARGET_TABLE} tgt ON src.employee_id = tgt.employee_id
WHERE src.employee_id >= 1001 AND tgt.employee_id IS NULL
ORDER BY src.employee_id
""")

print(f"Employees to sync: {preview_df.count()}")
display(preview_df)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 1.5: Normalize profit margins for existing 96 employees
# MAGIC
# MAGIC The original 96 employees have `profit_margin` values up to ~80%, which is unrealistic.
# MAGIC This step normalizes them to ranges that match the RCC demo data.

# COMMAND ----------

print("Normalizing profit margins for existing employees...")

# Use deterministic randomization based on employee_id for reproducibility
normalize_sql = f"""
UPDATE {TARGET_TABLE}
SET profit_margin = CASE
    -- Principal/Partner: 10-22%
    WHEN position LIKE '%Principal%' OR position LIKE '%Partner%'
        THEN ROUND(10 + (ABS(HASH(employee_id, 42)) % 1200) / 100.0, 1)
    -- Senior Manager: 15-28%
    WHEN position LIKE '%Senior Manager%' OR position LIKE '%Sr. Manager%' OR position LIKE '%Director%'
        THEN ROUND(15 + (ABS(HASH(employee_id, 42)) % 1300) / 100.0, 1)
    -- Manager: 22-35%
    WHEN position LIKE '%Manager%'
        THEN ROUND(22 + (ABS(HASH(employee_id, 42)) % 1300) / 100.0, 1)
    -- Senior Consultant: 28-42%
    WHEN position LIKE '%Senior Consultant%' OR position LIKE '%Sr. Consultant%' OR position LIKE '%Lead%'
        THEN ROUND(28 + (ABS(HASH(employee_id, 42)) % 1400) / 100.0, 1)
    -- Consultant: 35-50%
    WHEN position LIKE '%Consultant%' AND position NOT LIKE '%Senior%' AND position NOT LIKE '%Sr.%'
        THEN ROUND(35 + (ABS(HASH(employee_id, 42)) % 1500) / 100.0, 1)
    -- Associate: 45-60%
    WHEN position LIKE '%Associate%' OR position LIKE '%Analyst%' OR position LIKE '%Junior%' OR position LIKE '%Jr.%'
        THEN ROUND(45 + (ABS(HASH(employee_id, 42)) % 1500) / 100.0, 1)
    -- Default fallback: 25-40%
    ELSE ROUND(25 + (ABS(HASH(employee_id, 42)) % 1500) / 100.0, 1)
END
WHERE employee_id < 1001
"""

spark.sql(normalize_sql)
print("Profit margins normalized for existing 96 employees")

# Verify the new distribution
verify_margins = spark.sql(f"""
SELECT
    CASE
        WHEN position LIKE '%Principal%' OR position LIKE '%Partner%' THEN 'Principal/Partner'
        WHEN position LIKE '%Senior Manager%' OR position LIKE '%Sr. Manager%' OR position LIKE '%Director%' THEN 'Senior Manager'
        WHEN position LIKE '%Manager%' THEN 'Manager'
        WHEN position LIKE '%Senior Consultant%' OR position LIKE '%Sr. Consultant%' OR position LIKE '%Lead%' THEN 'Senior Consultant'
        WHEN position LIKE '%Consultant%' AND position NOT LIKE '%Senior%' AND position NOT LIKE '%Sr.%' THEN 'Consultant'
        ELSE 'Associate/Other'
    END AS seniority_tier,
    COUNT(*) AS cnt,
    ROUND(MIN(profit_margin), 1) AS min_margin,
    ROUND(AVG(profit_margin), 1) AS avg_margin,
    ROUND(MAX(profit_margin), 1) AS max_margin
FROM {TARGET_TABLE}
WHERE employee_id < 1001
GROUP BY 1
ORDER BY avg_margin
""")
display(verify_margins)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 2: Insert into base `employees` table
# MAGIC
# MAGIC Column mapping from `employees_cfo` → `employees`:
# MAGIC | employees column | Source | Notes |
# MAGIC |-----------------|--------|-------|
# MAGIC | employee_id | employee_id | Direct |
# MAGIC | full_name | full_name | Direct |
# MAGIC | position | position | Direct |
# MAGIC | service_line | service_line | Direct |
# MAGIC | location | location | Direct |
# MAGIC | region | region | Direct |
# MAGIC | skills | skills | Already JSON array format in employees_cfo |
# MAGIC | available | is_available | Map boolean → string ("Available" / NULL) |
# MAGIC | biography | Generated | "I am a {position} in the {service_line} service line..." pattern |
# MAGIC | skills_embed | skills | Space-separated skill names (matches existing pattern) |
# MAGIC | hourly_rate | billing_rate | The client-facing rate (matches existing column semantics) |
# MAGIC | profit_margin | Computed | `ROUND((billing_rate - cost_rate) / billing_rate * 100, 1)` |

# COMMAND ----------

insert_sql = f"""
INSERT INTO {TARGET_TABLE}
(employee_id, full_name, position, service_line, location, region, skills,
 available, biography, skills_embed, hourly_rate, profit_margin)
SELECT
    src.employee_id,
    src.full_name,
    src.position,
    src.service_line,
    src.location,
    src.region,
    -- skills is already a STRING in JSON format (e.g., '["Python","SQL"]') — pass through directly
    src.skills AS skills,
    -- Map boolean is_available to string (existing table uses string or null)
    CASE WHEN src.is_available = TRUE THEN 'Available' ELSE NULL END AS available,
    -- Generate placeholder biography (will be replaced by notebook 10 LLM generation)
    CONCAT(
        'I am a ', src.position, ' in the ', src.service_line,
        ' service line based in ', src.location, '.'
    ) AS biography,
    -- skills_embed: strip JSON formatting to get space-separated skill names
    REPLACE(REPLACE(REPLACE(REPLACE(src.skills, '["', ''), '"]', ''), '","', ' '), '"', '') AS skills_embed,
    -- hourly_rate: use billing_rate (client-facing rate)
    src.billing_rate AS hourly_rate,
    -- profit_margin: derived from billing and cost rates
    ROUND((src.billing_rate - src.cost_rate) / NULLIF(src.billing_rate, 0) * 100, 1) AS profit_margin
FROM {SOURCE_TABLE} src
LEFT JOIN {TARGET_TABLE} tgt ON src.employee_id = tgt.employee_id
WHERE src.employee_id >= 1001
  AND tgt.employee_id IS NULL
"""

spark.sql(insert_sql)
print("Insert complete!")
print(f"\nSQL executed:\n{insert_sql}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 3: Verify (run after uncommenting Step 2)

# COMMAND ----------

verify_df = spark.sql(f"""
SELECT employee_id, full_name, position, service_line, skills, available, hourly_rate, profit_margin
FROM {TARGET_TABLE}
WHERE employee_id >= 1001
ORDER BY employee_id
""")
print(f"Synced employees in base table: {verify_df.count()}")
display(verify_df)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 4: Trigger VSI re-sync (run after Step 3 verifies)
# MAGIC
# MAGIC After inserting, the `employees_vsi` Vector Search Index needs to re-sync
# MAGIC to pick up the new rows. This happens automatically if the index is set to
# MAGIC continuous sync mode. Otherwise, trigger manually:
# MAGIC
# MAGIC ```python
# MAGIC from databricks.vector_search.client import VectorSearchClient
# MAGIC vsc = VectorSearchClient()
# MAGIC vsc.get_index(
# MAGIC     endpoint_name="one-env-shared-endpoint-0",
# MAGIC     index_name="financial_services.billable_brilliance.employees_vsi"
# MAGIC ).sync()
# MAGIC ```
