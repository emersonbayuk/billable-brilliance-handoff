# Databricks notebook source
# MAGIC %md
# MAGIC # 06 - Create skill_demand_supply_cfo Table
# MAGIC
# MAGIC The **bridge table** that enables Genie to explain WHY contractor costs are rising.
# MAGIC
# MAGIC Shows monthly demand vs internal FTE supply per skill, with the gap driving contractor fills.
# MAGIC
# MAGIC **Genie chain**: "What's going on with demand and supply?" → query this table → find that
# MAGIC AI, Tax SME, SQL, Healthcare SME have Critical gaps → "Projected contractor use is set to
# MAGIC increase because of lagging skill sets."
# MAGIC
# MAGIC **Prerequisites**: Run notebooks 01-05 first.

# COMMAND ----------

dbutils.widgets.text("catalog", "financial_services")
dbutils.widgets.text("schema", "billable_brilliance")
CATALOG = dbutils.widgets.get("catalog")
SCHEMA = dbutils.widgets.get("schema")
TABLE = f"{CATALOG}.{SCHEMA}.skill_demand_supply_cfo"
EMPLOYEES_TABLE = f"{CATALOG}.{SCHEMA}.employees_cfo"

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 1: Create the table

# COMMAND ----------

spark.sql(f"DROP TABLE IF EXISTS {TABLE}")

spark.sql(f"""
CREATE TABLE {TABLE} (
    month DATE,
    skill STRING,
    skill_type STRING,
    demand_headcount INT,
    supply_headcount INT,
    gap_headcount INT,
    contractor_fills INT,
    contractor_cost DOUBLE,
    gap_severity STRING,
    is_forecast BOOLEAN
)
USING DELTA
COMMENT 'Monthly skill demand vs internal FTE supply. Positive gap_headcount means demand exceeds supply, filled by contractors at 30-50% cost premium. Critical gaps in AI, Tax SME, SQL, Healthcare SME are the root cause of rising contractor costs visible in monthly_metrics_cfo.'
""")

print(f"Table {TABLE} created.")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 2: Get current FTE supply per skill from employees_cfo
# MAGIC
# MAGIC This gives us the real supply baseline from the employee data.

# COMMAND ----------

# Count FTEs per skill (explode the skills array)
supply_df = spark.sql(f"""
SELECT skill, COUNT(*) as fte_count
FROM {EMPLOYEES_TABLE}
LATERAL VIEW EXPLODE(SPLIT(TRIM(BOTH '[]' FROM skills), ', ')) AS skill
WHERE employee_type = 'FTE' AND seniority_level IS NOT NULL
GROUP BY skill
ORDER BY fte_count DESC
""")

display(supply_df)

supply_baseline = {row["skill"]: row["fte_count"] for row in supply_df.collect()}
print(f"\nFTE supply baseline per skill:")
for skill, count in sorted(supply_baseline.items(), key=lambda x: -x[1]):
    print(f"  {skill}: {count} FTEs")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 3: Generate 12 months of demand vs supply data
# MAGIC
# MAGIC **Narrative**:
# MAGIC - Scarce skills (AI, Tax SME, SQL, Healthcare SME): demand >> supply, gap widening, Critical
# MAGIC - Abundant skills: demand ≈ supply, small/no gap, Adequate
# MAGIC - Forecast months: gaps widen for scarce skills, contractor fills increase

# COMMAND ----------

import random
from datetime import date
from dateutil.relativedelta import relativedelta

random.seed(55)

today = date.today()

# All 11 skills in the vocabulary
ALL_SKILLS = [
    "AI", "SQL", "Python", "Data Engineering", "Excel", "Project Management",
    "Tax SME", "Healthcare SME", "FINS SME", "Audit SME", "Accounting SME"
]

SKILL_TYPES = {
    "AI": "Technical", "SQL": "Technical", "Python": "Technical",
    "Data Engineering": "Technical", "Excel": "Technical", "Project Management": "Technical",
    "Tax SME": "Business", "Healthcare SME": "Business", "FINS SME": "Business",
    "Audit SME": "Business", "Accounting SME": "Business"
}

# Scarce vs abundant categorization
SCARCE_SKILLS = {"AI", "Tax SME", "SQL", "Healthcare SME"}

# Average contractor cost rate per hour by skill type (1.3-1.5x FTE rates)
# Based on typical seniority for each skill
CONTRACTOR_HOURLY_RATES = {
    "AI": 280,              # High-demand, specialist
    "SQL": 195,             # Mid-level specialist
    "Tax SME": 250,         # Domain specialist
    "Healthcare SME": 240,  # Domain specialist
    "Python": 165,          # Common, lower premium
    "Data Engineering": 175,
    "Excel": 130,
    "Project Management": 190,
    "FINS SME": 210,
    "Audit SME": 200,
    "Accounting SME": 180,
}

HOURS_PER_MONTH = 173  # ~40hrs/wk * 4.33 weeks

records = []

for month_idx in range(12):
    month_date = (today.replace(day=1) - relativedelta(months=5 - month_idx))
    is_forecast = month_idx >= 6

    for skill in ALL_SKILLS:
        is_scarce = skill in SCARCE_SKILLS
        skill_type = SKILL_TYPES[skill]
        base_supply = supply_baseline.get(skill, 10)

        # ── Supply: FTEs with this skill ──
        # Abundant skills: supply grows slowly with hiring
        # Scarce skills: supply stays flat or grows very slowly
        if is_scarce:
            supply_growth = 1.0 + (month_idx * 0.002)  # nearly flat
        else:
            supply_growth = 1.0 + (month_idx * 0.008)  # steady hiring

        supply = max(1, round(base_supply * supply_growth + random.uniform(-1, 1)))

        # ── Demand: positions requiring this skill ──
        # Demand grows for all skills as the firm wins more work
        # Scarce skills: demand grows faster (these are the hot skills)
        if is_scarce:
            # Scarce: demand starts higher than supply and grows fast
            base_demand = round(base_supply * 1.4)  # start 40% above supply
            demand_growth = 1.0 + (month_idx * 0.035)  # fast growth
            demand = max(1, round(base_demand * demand_growth + random.uniform(-1, 2)))
        else:
            # Abundant: demand roughly matches supply, small gap
            base_demand = round(base_supply * 0.95)  # start slightly below supply
            demand_growth = 1.0 + (month_idx * 0.012)
            demand = max(1, round(base_demand * demand_growth + random.uniform(-2, 2)))

        # ── Gap ──
        gap = demand - supply

        # ── Contractor fills: covers most of the positive gap ──
        if gap > 0:
            fill_rate = random.uniform(0.70, 0.95)
            contractor_fills = max(0, round(gap * fill_rate))
        else:
            contractor_fills = 0

        # ── Contractor cost ──
        hourly_rate = CONTRACTOR_HOURLY_RATES.get(skill, 180)
        contractor_cost = round(contractor_fills * hourly_rate * HOURS_PER_MONTH, 0)

        # ── Gap severity ──
        if gap > 5:
            severity = "Critical"
        elif gap >= 2:
            severity = "Moderate"
        else:
            severity = "Adequate"

        records.append((
            month_date, skill, skill_type,
            demand, supply, gap,
            contractor_fills, contractor_cost, severity,
            is_forecast
        ))

print(f"Generated {len(records)} skill demand/supply records")
print(f"Months: {records[0][0]} to {records[-1][0]}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 4: Write to table

# COMMAND ----------

from pyspark.sql.types import (
    StructType, StructField, IntegerType, StringType, DoubleType, DateType, BooleanType
)

schema = StructType([
    StructField("month", DateType()),
    StructField("skill", StringType()),
    StructField("skill_type", StringType()),
    StructField("demand_headcount", IntegerType()),
    StructField("supply_headcount", IntegerType()),
    StructField("gap_headcount", IntegerType()),
    StructField("contractor_fills", IntegerType()),
    StructField("contractor_cost", DoubleType()),
    StructField("gap_severity", StringType()),
    StructField("is_forecast", BooleanType()),
])

df = spark.createDataFrame(records, schema)
df.write.mode("overwrite").saveAsTable(TABLE)

print(f"Wrote {df.count()} records to {TABLE}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 5: Verify — Skill gaps by severity

# COMMAND ----------

# Latest month: which skills are Critical?
display(spark.sql(f"""
SELECT skill, skill_type, gap_severity,
       demand_headcount, supply_headcount, gap_headcount,
       contractor_fills, contractor_cost
FROM {TABLE}
WHERE month = (SELECT MAX(month) FROM {TABLE} WHERE is_forecast = FALSE)
ORDER BY gap_headcount DESC
"""))

# COMMAND ----------

# Trend: scarce skills gap widening over time
display(spark.sql(f"""
SELECT month, skill, is_forecast, gap_headcount, contractor_fills, gap_severity
FROM {TABLE}
WHERE skill IN ('AI', 'Tax SME', 'SQL', 'Healthcare SME')
ORDER BY skill, month
"""))

# COMMAND ----------

# Total contractor cost by month (should match outsourcing trend narrative)
display(spark.sql(f"""
SELECT month, is_forecast,
       SUM(contractor_fills) as total_contractor_fills,
       ROUND(SUM(contractor_cost), 0) as total_contractor_cost,
       SUM(CASE WHEN gap_severity = 'Critical' THEN 1 ELSE 0 END) as critical_skills
FROM {TABLE}
GROUP BY month, is_forecast
ORDER BY month
"""))

# COMMAND ----------

# Summary: which skills are driving contractor spend?
display(spark.sql(f"""
SELECT skill, skill_type,
       ROUND(SUM(contractor_cost), 0) as total_contractor_spend,
       ROUND(AVG(gap_headcount), 1) as avg_gap,
       MAX(gap_severity) as worst_severity
FROM {TABLE}
GROUP BY skill, skill_type
ORDER BY total_contractor_spend DESC
"""))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Done
# MAGIC
# MAGIC `skill_demand_supply_cfo` created with 12 months × 11 skills = 132 records.
# MAGIC
# MAGIC **Genie can now answer**:
# MAGIC - "Why are contractor costs increasing?" → Critical gaps in AI, Tax SME, SQL, Healthcare SME
# MAGIC - "Which skills have the biggest gaps?" → Query WHERE gap_severity = 'Critical'
# MAGIC - "Projected contractor use is set to increase because of lagging skill sets" → Forecast months show widening gaps
# MAGIC
# MAGIC Next: Run `07_add_table_comments` to add semantic metadata for Genie.