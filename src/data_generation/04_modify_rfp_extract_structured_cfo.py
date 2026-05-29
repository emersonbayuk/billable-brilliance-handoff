# Databricks notebook source
# MAGIC %md
# MAGIC # 04 - Modify rfp_extract_structured_cfo Table
# MAGIC
# MAGIC Adds pipeline management columns to the existing RFP table:
# MAGIC - `rfp_status` - New, In Review, Proposal Sent, Won, Lost, Expired
# MAGIC - `received_date` - When the RFP was received
# MAGIC - `estimated_deal_value` - Revenue at risk from stale pipeline
# MAGIC - `assigned_partner` - Who owns this RFP
# MAGIC - `total_positions_required` / `contractor_positions_required` - Headcount needs
# MAGIC - `project_duration_weeks` - Clean numeric duration
# MAGIC
# MAGIC **Demo narrative**: Michael Torres has 2 RFPs sitting in "New" status for 25+ days
# MAGIC with $3.5M combined value - revenue sitting unactioned.
# MAGIC
# MAGIC **Prerequisite**: Run notebook 01 first (for partner names consistency).

# COMMAND ----------

dbutils.widgets.text("catalog", "financial_services")
dbutils.widgets.text("schema", "billable_brilliance")
CATALOG = dbutils.widgets.get("catalog")
SCHEMA = dbutils.widgets.get("schema")
TABLE = f"{CATALOG}.{SCHEMA}.rfp_extract_structured_cfo"

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 1: Inspect existing data

# COMMAND ----------

df_existing = spark.sql(f"SELECT * FROM {TABLE} LIMIT 3")
display(df_existing)
print(f"Total RFPs: {spark.sql(f'SELECT COUNT(*) FROM {TABLE}').collect()[0][0]}")
print(f"Columns: {df_existing.columns}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 2: Add new columns

# COMMAND ----------

existing_cols = [c.col_name for c in spark.sql(f"DESCRIBE {TABLE}").collect()]
print(f"Existing columns: {existing_cols}")

new_columns = {
    "rfp_status": "STRING",
    "received_date": "DATE",
    "estimated_deal_value": "DOUBLE",
    "assigned_partner": "STRING",
    "total_positions_required": "INT",
    "contractor_positions_required": "INT",
    "project_duration_weeks": "INT",
}

for col_name, col_type in new_columns.items():
    if col_name not in existing_cols:
        spark.sql(f"ALTER TABLE {TABLE} ADD COLUMN {col_name} {col_type}")
        print(f"Added column: {col_name} ({col_type})")
    else:
        print(f"Column already exists: {col_name}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 3: Generate pipeline status data

# COMMAND ----------

import random
from datetime import date, timedelta

random.seed(42)

today = date.today()

# Partners pool
PARTNERS = [
    "Michael Torres", "Linda Patel", "David Kim", "Jennifer Liu",
    "Angela Reeves", "Thomas Whitfield", "Karen Yamamoto", "James Okafor", "Diana Cheng"
]

# Status distribution: most should be actionable states for the demo
STATUS_WEIGHTS = {
    "New": 0.25,           # Unactioned - the problem
    "In Review": 0.20,     # Being worked on
    "Proposal Sent": 0.15, # Responded
    "Won": 0.25,           # Converted
    "Lost": 0.10,          # Lost
    "Expired": 0.05,       # Timed out
}

rfps = spark.sql(f"SELECT RFP_ID, client_name, project_title, project_timeline FROM {TABLE}").collect()
print(f"Processing {len(rfps)} RFPs...")

updates = []

# Reserve first 2 RFPs for Michael Torres's stale pipeline (demo narrative)
torres_rfp_ids = set()
for i, rfp in enumerate(rfps):
    rfp_id = rfp["RFP_ID"]

    # First 2 RFPs: Michael Torres's stale pipeline
    if i < 2:
        partner = "Michael Torres"
        status = "New"
        received_date = today - timedelta(days=random.randint(25, 40))
        deal_value = round(random.uniform(1500000, 2200000), -3)
        torres_rfp_ids.add(rfp_id)
    else:
        partner = random.choice(PARTNERS)

        # Weighted random status
        r = random.random()
        cumulative = 0
        status = "New"
        for s, w in STATUS_WEIGHTS.items():
            cumulative += w
            if r <= cumulative:
                status = s
                break

        # Received date based on status
        if status == "Won":
            received_date = today - timedelta(days=random.randint(60, 180))
        elif status == "Lost" or status == "Expired":
            received_date = today - timedelta(days=random.randint(45, 120))
        elif status == "Proposal Sent":
            received_date = today - timedelta(days=random.randint(14, 45))
        elif status == "In Review":
            received_date = today - timedelta(days=random.randint(5, 25))
        else:  # New
            received_date = today - timedelta(days=random.randint(3, 35))

        deal_value = round(random.uniform(500000, 3500000), -3)

    # Duration: parse from project_timeline or generate
    timeline = rfp["project_timeline"] or ""
    duration_weeks = None
    if timeline:
        import re
        week_match = re.search(r"(\d+)\s*week", timeline.lower())
        month_match = re.search(r"(\d+)\s*month", timeline.lower())
        if week_match:
            duration_weeks = int(week_match.group(1))
        elif month_match:
            duration_weeks = int(month_match.group(1)) * 4
    if not duration_weeks:
        duration_weeks = random.randint(8, 32)

    # Position requirements
    total_positions = random.randint(4, 15)
    contractor_positions = random.randint(1, max(1, total_positions // 3))

    updates.append((rfp_id, status, received_date, deal_value, partner,
                     total_positions, contractor_positions, duration_weeks))

# Summary
status_counts = {}
for u in updates:
    status_counts[u[1]] = status_counts.get(u[1], 0) + 1
print(f"Status distribution: {status_counts}")

torres_updates = [u for u in updates if u[4] == "Michael Torres"]
print(f"\nMichael Torres RFPs: {len(torres_updates)}")
for u in torres_updates:
    days_old = (today - u[2]).days
    print(f"  RFP {u[0]} | {u[1]} | {days_old} days old | ${u[3]:,.0f}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 4: Apply updates via MERGE

# COMMAND ----------

from pyspark.sql.types import (
    StructType, StructField, IntegerType, StringType, DoubleType, DateType
)

schema = StructType([
    StructField("RFP_ID", IntegerType()),
    StructField("rfp_status", StringType()),
    StructField("received_date", DateType()),
    StructField("estimated_deal_value", DoubleType()),
    StructField("assigned_partner", StringType()),
    StructField("total_positions_required", IntegerType()),
    StructField("contractor_positions_required", IntegerType()),
    StructField("project_duration_weeks", IntegerType()),
])

df_updates = spark.createDataFrame(updates, schema)
df_updates.createOrReplaceTempView("rfp_updates")

display(df_updates.limit(5))

# COMMAND ----------

spark.sql(f"""
MERGE INTO {TABLE} AS target
USING rfp_updates AS source
ON target.RFP_ID = source.RFP_ID
WHEN MATCHED THEN UPDATE SET
    target.rfp_status = source.rfp_status,
    target.received_date = source.received_date,
    target.estimated_deal_value = source.estimated_deal_value,
    target.assigned_partner = source.assigned_partner,
    target.total_positions_required = source.total_positions_required,
    target.contractor_positions_required = source.contractor_positions_required,
    target.project_duration_weeks = source.project_duration_weeks
""")

print("MERGE complete.")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 5: Verify

# COMMAND ----------

# Stale pipeline: RFPs in "New" status for 20+ days
display(spark.sql(f"""
SELECT RFP_ID, client_name, project_title, rfp_status, assigned_partner,
       received_date, DATEDIFF(CURRENT_DATE(), received_date) as days_since_received,
       estimated_deal_value
FROM {TABLE}
WHERE rfp_status = 'New' AND DATEDIFF(CURRENT_DATE(), received_date) >= 20
ORDER BY days_since_received DESC
"""))

# COMMAND ----------

# Overall pipeline summary
display(spark.sql(f"""
SELECT rfp_status, COUNT(*) as count,
       ROUND(SUM(estimated_deal_value), 0) as total_pipeline_value,
       ROUND(AVG(DATEDIFF(CURRENT_DATE(), received_date)), 0) as avg_days_old
FROM {TABLE}
GROUP BY rfp_status
ORDER BY count DESC
"""))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Done
# MAGIC `rfp_extract_structured_cfo` now has pipeline status data.
# MAGIC Michael Torres has 2 RFPs in "New" status for 25+ days with ~$3.5M combined value.
# MAGIC
# MAGIC Next: Run `05_create_monthly_metrics_cfo` for trend chart data.