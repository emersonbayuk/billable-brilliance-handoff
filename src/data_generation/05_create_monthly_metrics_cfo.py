# Databricks notebook source
# MAGIC %md
# MAGIC # 05 - Create monthly_metrics_cfo Table (+ sold_projects_monthly_cfo)
# MAGIC
# MAGIC Creates two tables for the HR dashboard:
# MAGIC
# MAGIC ### 1. `monthly_metrics_cfo`
# MAGIC 12 months of data (6 past + 6 forecast) for:
# MAGIC - **Slot 1**: Utilization trend chart (multi-line by seniority cohort)
# MAGIC - **Slot 3**: Outsourcing mix trend chart (stacked bar: contractor vs FTE cost)
# MAGIC - Summary tiles (headcount, utilization rate, outsourcing rate)
# MAGIC
# MAGIC **Narrative**:
# MAGIC - Utilization trending up across all levels (demand increasing)
# MAGIC - Senior Consultants' utilization dips below Managers/Sr Managers in last 2 historical
# MAGIC   months and forecast ("underutilizing junior resources → worse margins")
# MAGIC - Contractor costs spike in Feb 2026 and continue rising in forecast
# MAGIC   (demand filled by contractors, not FTEs — compensating for supply gap)
# MAGIC
# MAGIC ### 2. `sold_projects_monthly_cfo`
# MAGIC 12 months (6 past + 6 forecast) for:
# MAGIC - **Slot 4**: Sold Projects with Open Headcount combo chart
# MAGIC - Bar = total contract value, Line = open headcount
# MAGIC - Both trending up; gap = "money left on the table"

# COMMAND ----------

dbutils.widgets.text("catalog", "financial_services")
dbutils.widgets.text("schema", "billable_brilliance")
CATALOG = dbutils.widgets.get("catalog")
SCHEMA = dbutils.widgets.get("schema")
METRICS_TABLE = f"{CATALOG}.{SCHEMA}.monthly_metrics_cfo"
SOLD_TABLE = f"{CATALOG}.{SCHEMA}.sold_projects_monthly_cfo"

# COMMAND ----------

# MAGIC %md
# MAGIC ## Part 1: monthly_metrics_cfo

# COMMAND ----------

# MAGIC %md
# MAGIC ### Step 1: Create/recreate the table (add is_forecast column)

# COMMAND ----------

spark.sql(f"DROP TABLE IF EXISTS {METRICS_TABLE}")

spark.sql(f"""
CREATE TABLE {METRICS_TABLE} (
    month DATE,
    seniority_level STRING,
    region STRING,
    total_headcount INT,
    budgeted_headcount INT,
    billable_hours DOUBLE,
    available_hours DOUBLE,
    utilization_rate DOUBLE,
    total_billing_revenue DOUBLE,
    total_cost DOUBLE,
    contractor_cost DOUBLE,
    fte_cost DOUBLE,
    is_forecast BOOLEAN
)
USING DELTA
COMMENT 'Monthly aggregated metrics by seniority and region - 6mo past + 6mo forecast for HR dashboard'
""")

print(f"Table {METRICS_TABLE} created.")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Step 2: Generate 12 months of data (6 past + 6 forecast)

# COMMAND ----------

import random
from datetime import date
from dateutil.relativedelta import relativedelta

random.seed(42)

today = date.today()

SENIORITY_LEVELS = [
    "Partner", "Principal", "Senior Manager", "Manager",
    "Senior Consultant", "Consultant", "Associate"
]

REGIONS = ["AMER", "EMEA", "APAC", "LATAM"]

# Base headcount per seniority per region
BASE_HEADCOUNT = {
    "Partner":            {"AMER": 12, "EMEA": 6, "APAC": 4, "LATAM": 2},
    "Principal":          {"AMER": 20, "EMEA": 10, "APAC": 6, "LATAM": 3},
    "Senior Manager":     {"AMER": 30, "EMEA": 15, "APAC": 10, "LATAM": 5},
    "Manager":            {"AMER": 45, "EMEA": 22, "APAC": 14, "LATAM": 7},
    "Senior Consultant":  {"AMER": 55, "EMEA": 28, "APAC": 18, "LATAM": 8},
    "Consultant":         {"AMER": 65, "EMEA": 32, "APAC": 20, "LATAM": 10},
    "Associate":          {"AMER": 40, "EMEA": 18, "APAC": 12, "LATAM": 6},
}

# ──────────────────────────────────────────────────────────────────────
# Base utilization by seniority — these are the STARTING values (month 0).
# All levels trend upward over 12 months (demand increasing).
# Senior Consultants will get a special dip in months 5-11.
# ──────────────────────────────────────────────────────────────────────
BASE_UTILIZATION = {
    "Partner": 52, "Principal": 62, "Senior Manager": 69,
    "Manager": 75, "Senior Consultant": 80, "Consultant": 83, "Associate": 86
}

# Per-month upward trend: each seniority gets this much utilization increase per month
UTIL_MONTHLY_INCREASE = {
    "Partner": 0.4, "Principal": 0.5, "Senior Manager": 0.6,
    "Manager": 0.7, "Senior Consultant": 0.7, "Consultant": 0.6, "Associate": 0.5
}

# Average billing rate by seniority (for revenue calc)
AVG_BILLING_RATE = {
    "Partner": 525, "Principal": 400, "Senior Manager": 315,
    "Manager": 250, "Senior Consultant": 200, "Consultant": 160, "Associate": 120
}

# Average cost rate by seniority
AVG_COST_RATE = {
    "Partner": 300, "Principal": 215, "Senior Manager": 175,
    "Manager": 140, "Senior Consultant": 105, "Consultant": 82, "Associate": 60
}

records = []

for month_idx in range(12):
    # Month 0 = 6 months ago, month 5 = last month, month 6 = this month (forecast start)
    month_date = (today.replace(day=1) - relativedelta(months=5 - month_idx))
    is_forecast = month_idx >= 6  # months 6-11 are forecast

    for seniority in SENIORITY_LEVELS:
        for region in REGIONS:
            base_hc = BASE_HEADCOUNT[seniority][region]

            # ── Headcount: slight growth, budget gap widening ──
            growth_factor = 1.0 + (month_idx * 0.004) + random.uniform(-0.02, 0.02)
            actual_hc = max(1, round(base_hc * growth_factor))
            # Budget grows faster than actual (demand outpacing hiring)
            budget_growth = 1.0 + (month_idx * 0.008) + random.uniform(-0.01, 0.01)
            budgeted_hc = max(actual_hc, round(base_hc * budget_growth))

            # ── Available hours: headcount * ~173 hours/month ──
            available_hours = round(actual_hc * 173 * random.uniform(0.95, 1.0), 0)

            # ── Utilization: upward trend with Sr Consultant dip ──
            base_util = BASE_UTILIZATION[seniority]
            monthly_increase = UTIL_MONTHLY_INCREASE[seniority]
            util_rate = base_util + (month_idx * monthly_increase)

            # SPECIAL: Senior Consultants dip below Manager and Sr Manager
            # in the last 2 historical months (idx 4,5) and forecast (idx 6-11)
            if seniority == "Senior Consultant" and month_idx >= 4:
                # Drop utilization progressively
                dip_amount = 4.0 + (month_idx - 4) * 1.5  # 4, 5.5, 7, 8.5, 10, 11.5, 13
                util_rate = util_rate - dip_amount

            # Add small random noise
            util_rate = round(util_rate + random.uniform(-1.5, 1.5), 1)
            util_rate = max(20, min(98, util_rate))

            billable_hours = round(available_hours * util_rate / 100, 0)

            # ── Revenue and cost ──
            billing_rate = AVG_BILLING_RATE[seniority]
            cost_rate = AVG_COST_RATE[seniority]

            total_revenue = round(billable_hours * billing_rate, 0)
            total_cost = round(actual_hc * 173 * cost_rate, 0)

            # ── Contractor vs FTE cost split ──
            # Gradual rise, spike in month 5 (Feb 2026), then continues rising in forecast
            base_contractor_pct = 0.13 + (month_idx * 0.005)

            if month_idx == 5:
                # Spike in last historical month (Feb 2026) — skills gap driving contractor use
                base_contractor_pct += 0.06
            elif month_idx >= 6:
                # Forecast: demand being filled by contractors, not FTEs
                base_contractor_pct += 0.06 + (month_idx - 6) * 0.02

            contractor_pct = base_contractor_pct + random.uniform(-0.01, 0.01)
            contractor_pct = max(0.08, min(0.45, contractor_pct))

            contractor_cost = round(total_cost * contractor_pct, 0)
            fte_cost = round(total_cost - contractor_cost, 0)

            records.append((
                month_date, seniority, region,
                actual_hc, budgeted_hc,
                billable_hours, available_hours, util_rate,
                total_revenue, total_cost, contractor_cost, fte_cost,
                is_forecast
            ))

print(f"Generated {len(records)} monthly metric records")
print(f"Months covered: {records[0][0]} to {records[-1][0]}")
print(f"Historical months: {records[0][0]} to {[r for r in records if not r[12]][-1][0]}")
print(f"Forecast months: {[r for r in records if r[12]][0][0]} to {records[-1][0]}")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Step 3: Write to table

# COMMAND ----------

from pyspark.sql.types import (
    StructType, StructField, IntegerType, StringType, DoubleType, DateType, BooleanType
)

schema = StructType([
    StructField("month", DateType()),
    StructField("seniority_level", StringType()),
    StructField("region", StringType()),
    StructField("total_headcount", IntegerType()),
    StructField("budgeted_headcount", IntegerType()),
    StructField("billable_hours", DoubleType()),
    StructField("available_hours", DoubleType()),
    StructField("utilization_rate", DoubleType()),
    StructField("total_billing_revenue", DoubleType()),
    StructField("total_cost", DoubleType()),
    StructField("contractor_cost", DoubleType()),
    StructField("fte_cost", DoubleType()),
    StructField("is_forecast", BooleanType()),
])

df_metrics = spark.createDataFrame(records, schema)
df_metrics.write.mode("overwrite").saveAsTable(METRICS_TABLE)

print(f"Wrote {df_metrics.count()} records to {METRICS_TABLE}")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Step 4: Verify — Utilization by seniority (show Sr Consultant dip)

# COMMAND ----------

# Utilization trend across all regions — look for Sr Consultant dipping below Manager/Sr Manager
display(spark.sql(f"""
SELECT month, seniority_level, is_forecast,
       ROUND(SUM(billable_hours) / SUM(available_hours) * 100, 1) as utilization_pct
FROM {METRICS_TABLE}
GROUP BY month, seniority_level, is_forecast
ORDER BY month, seniority_level
"""))

# COMMAND ----------

# Quick check: Sr Consultant vs Manager vs Sr Manager in last months
display(spark.sql(f"""
SELECT month, seniority_level, is_forecast,
       ROUND(SUM(billable_hours) / SUM(available_hours) * 100, 1) as utilization_pct
FROM {METRICS_TABLE}
WHERE seniority_level IN ('Senior Consultant', 'Manager', 'Senior Manager')
GROUP BY month, seniority_level, is_forecast
ORDER BY month, seniority_level
"""))

# COMMAND ----------

# Outsourcing mix trend — check spike in Feb 2026 and rising forecast
display(spark.sql(f"""
SELECT month, is_forecast,
       ROUND(SUM(contractor_cost), 0) as contractor_cost,
       ROUND(SUM(fte_cost), 0) as fte_cost,
       ROUND(SUM(contractor_cost) / SUM(total_cost) * 100, 1) as contractor_pct
FROM {METRICS_TABLE}
GROUP BY month, is_forecast
ORDER BY month
"""))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Part 2: sold_projects_monthly_cfo (Slot 4)

# COMMAND ----------

# MAGIC %md
# MAGIC ### Step 5: Create the table

# COMMAND ----------

spark.sql(f"DROP TABLE IF EXISTS {SOLD_TABLE}")

spark.sql(f"""
CREATE TABLE {SOLD_TABLE} (
    month DATE,
    sold_contract_value DOUBLE,
    open_headcount INT,
    is_forecast BOOLEAN
)
USING DELTA
COMMENT 'Monthly sold project contract values and open headcount for Slot 4 combo chart'
""")

print(f"Table {SOLD_TABLE} created.")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Step 6: Generate 12 months of sold projects data
# MAGIC
# MAGIC **Narrative**: Contract value growing month over month (demand increasing).
# MAGIC Open headcount (unfilled positions) also growing — supply can't keep up.
# MAGIC The widening gap = "money left on the table."

# COMMAND ----------

import random
from datetime import date
from dateutil.relativedelta import relativedelta

random.seed(77)

today = date.today()

sold_records = []

for month_idx in range(12):
    month_date = (today.replace(day=1) - relativedelta(months=5 - month_idx))
    is_forecast = month_idx >= 6

    # Sold contract value: growing from ~$2M to ~$4M (past), then ~$4M to ~$7M (forecast)
    if not is_forecast:
        # Past: steady growth from ~$2M to ~$4M
        base_value = 2_000_000 + month_idx * 400_000
    else:
        # Forecast: accelerating growth from ~$4M to ~$7M
        forecast_idx = month_idx - 6
        base_value = 4_200_000 + forecast_idx * 500_000

    sold_value = round(base_value + random.uniform(-200_000, 300_000), -3)

    # Open headcount: growing from ~8 to ~18 (past), then ~20 to ~35 (forecast)
    if not is_forecast:
        base_hc = 8 + month_idx * 2
    else:
        forecast_idx = month_idx - 6
        base_hc = 20 + forecast_idx * 3

    open_hc = base_hc + random.randint(-1, 2)

    sold_records.append((month_date, sold_value, open_hc, is_forecast))

print(f"Generated {len(sold_records)} sold projects monthly records")
for r in sold_records:
    label = "FORECAST" if r[3] else "ACTUAL  "
    print(f"  {label} {r[0]} | ${r[1]:>10,.0f} | {r[2]} open HC")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Step 7: Write to table

# COMMAND ----------

from pyspark.sql.types import (
    StructType, StructField, IntegerType, DoubleType, DateType, BooleanType
)

sold_schema = StructType([
    StructField("month", DateType()),
    StructField("sold_contract_value", DoubleType()),
    StructField("open_headcount", IntegerType()),
    StructField("is_forecast", BooleanType()),
])

df_sold = spark.createDataFrame(sold_records, sold_schema)
df_sold.write.mode("overwrite").saveAsTable(SOLD_TABLE)

print(f"Wrote {df_sold.count()} records to {SOLD_TABLE}")

# COMMAND ----------

# Verify
display(spark.sql(f"SELECT * FROM {SOLD_TABLE} ORDER BY month"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Done
# MAGIC
# MAGIC **`monthly_metrics_cfo`**: 12 months (6 past + 6 forecast) across 7 seniority levels and 4 regions.
# MAGIC - All utilization trending up (demand increasing)
# MAGIC - Senior Consultants dip below Managers/Sr Managers in last 2 past months + forecast
# MAGIC - Contractor costs spike in Feb 2026, continue rising in forecast
# MAGIC
# MAGIC **`sold_projects_monthly_cfo`**: 12 months for Slot 4 combo chart.
# MAGIC - Contract value growing from ~$2M to ~$7M
# MAGIC - Open headcount growing from ~8 to ~35
# MAGIC - Widening gap = money left on the table
# MAGIC
# MAGIC All 5 data generation notebooks are complete. Run them in order:
# MAGIC 1. `01_modify_employees_cfo`
# MAGIC 2. `02_create_projects_cfo`
# MAGIC 3. `03_create_project_staffing_cfo`
# MAGIC 4. `04_modify_rfp_extract_structured_cfo`
# MAGIC 5. `05_create_monthly_metrics_cfo`