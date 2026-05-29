# Databricks notebook source
# MAGIC %md
# MAGIC # 03 - Create project_staffing_cfo Table
# MAGIC
# MAGIC Creates `project_staffing_cfo` - the junction table linking employees to projects
# MAGIC with per-seat margin data. This is the core table for:
# MAGIC - "Staffing Margin by Resource" view
# MAGIC - AI-recommended resource swaps
# MAGIC - Senior-heavy staffing detection
# MAGIC
# MAGIC **Demo narrative**: Michael Torres's projects are staffed 60%+ with Principals and
# MAGIC Senior Managers, resulting in per-seat margins of 15-22% on fixed-price contracts
# MAGIC that were priced for a balanced mix at 35% margin.
# MAGIC
# MAGIC **Prerequisites**: Run notebooks 01 and 02 first.

# COMMAND ----------

dbutils.widgets.text("catalog", "financial_services")
dbutils.widgets.text("schema", "billable_brilliance")
CATALOG = dbutils.widgets.get("catalog")
SCHEMA = dbutils.widgets.get("schema")
STAFFING_TABLE = f"{CATALOG}.{SCHEMA}.project_staffing_cfo"
PROJECTS_TABLE = f"{CATALOG}.{SCHEMA}.projects_cfo"
EMPLOYEES_TABLE = f"{CATALOG}.{SCHEMA}.employees_cfo"

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 1: Create the table

# COMMAND ----------

spark.sql(f"""
CREATE TABLE IF NOT EXISTS {STAFFING_TABLE} (
    staffing_id INT,
    project_id INT,
    employee_id INT,
    employee_name STRING,
    role_on_project STRING,
    seniority_level STRING,
    hours_per_week DOUBLE,
    billing_rate DOUBLE,
    cost_rate DOUBLE,
    staffing_margin DOUBLE,
    start_date DATE,
    end_date DATE,
    is_active BOOLEAN,
    employee_type STRING
)
USING DELTA
COMMENT 'Employee-to-project staffing assignments with per-seat margin data. Employee_type distinguishes FTE from Contractor. Contractors fill skill gaps at 30-50% cost premium.'
""")

print(f"Table {STAFFING_TABLE} created (or already exists).")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 2: Load projects and available employees

# COMMAND ----------

projects = spark.sql(f"""
SELECT project_id, project_name, partner_name, contract_value,
       staffed_headcount, start_date, end_date, margin_target
FROM {PROJECTS_TABLE}
WHERE status = 'Active'
""").collect()

employees = spark.sql(f"""
SELECT employee_id, full_name, position, seniority_level, service_line,
       billing_rate, cost_rate, is_available, employee_type
FROM {EMPLOYEES_TABLE}
WHERE seniority_level IS NOT NULL
""").collect()

print(f"Active projects: {len(projects)}")
print(f"Employees with seniority: {len(employees)}")

# Group employees by seniority for staffing assignment
from collections import defaultdict
emp_by_seniority = defaultdict(list)
for e in employees:
    emp_by_seniority[e["seniority_level"]].append(e)

for level, emps in emp_by_seniority.items():
    print(f"  {level}: {len(emps)} employees")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 3: Generate staffing assignments
# MAGIC
# MAGIC Key logic:
# MAGIC - Michael Torres's projects get 60%+ senior resources (Principals + Senior Managers)
# MAGIC - Other partners get a more balanced mix
# MAGIC - Per-seat margin on fixed-price contracts: when seniors are overstaffed on a contract
# MAGIC   priced for a balanced mix, their high cost rates eat into margins

# COMMAND ----------

import random
from datetime import date, timedelta

random.seed(42)

# Roles by seniority
ROLES_BY_SENIORITY = {
    "Partner": ["Engagement Partner", "Quality Review Partner"],
    "Principal": ["Lead Architect", "Technical Director", "Program Director", "Delivery Lead"],
    "Senior Manager": ["Solution Architect", "Stream Lead", "Technical Lead", "Platform Lead"],
    "Manager": ["Project Manager", "Workstream Lead", "Scrum Master", "Integration Lead"],
    "Senior Consultant": ["Senior Developer", "Senior Analyst", "Sr. Data Engineer", "Sr. Cloud Engineer"],
    "Consultant": ["Developer", "Data Engineer", "Business Analyst", "Cloud Engineer"],
    "Associate": ["Junior Analyst", "Junior Developer", "Associate Consultant", "Analyst"],
}

# Staffing mix profiles
# (seniority_level, proportion_of_team)
SENIOR_HEAVY_MIX = [
    ("Principal", 0.25),
    ("Senior Manager", 0.35),
    ("Manager", 0.20),
    ("Senior Consultant", 0.15),
    ("Consultant", 0.05),
]

BALANCED_MIX = [
    ("Principal", 0.08),
    ("Senior Manager", 0.12),
    ("Manager", 0.20),
    ("Senior Consultant", 0.25),
    ("Consultant", 0.25),
    ("Associate", 0.10),
]

today = date.today()
staffing_records = []
staffing_id = 1
used_employees = set()  # track assignments to avoid double-staffing

def pick_employee(seniority, exclude_ids):
    """Pick a random employee of the given seniority, avoiding duplicates."""
    candidates = [e for e in emp_by_seniority.get(seniority, [])
                  if e["employee_id"] not in exclude_ids]
    if not candidates:
        # Fall back to any employee of adjacent seniority
        for fallback in emp_by_seniority.keys():
            candidates = [e for e in emp_by_seniority.get(fallback, [])
                          if e["employee_id"] not in exclude_ids]
            if candidates:
                break
    if not candidates:
        return None
    return random.choice(candidates)

def compute_project_billing_rate(seniority, contract_value, headcount, duration_weeks):
    """
    On a fixed-price contract, the effective billing rate per person is constrained
    by the contract value. When seniors are overstaffed, their cost rate eats into
    the margin because the contract wasn't priced for that seniority mix.
    """
    # Revenue per person per hour = contract_value / (headcount * duration_weeks * 40)
    revenue_per_hour = contract_value / max(1, headcount * duration_weeks * 40)
    return round(revenue_per_hour, 2)

for proj in projects:
    proj_id = proj["project_id"]
    partner = proj["partner_name"]
    headcount = proj["staffed_headcount"]
    contract_val = proj["contract_value"]
    duration_weeks = max(1, (proj["end_date"] - proj["start_date"]).days // 7)
    proj_start = proj["start_date"]
    proj_end = proj["end_date"]

    # Choose staffing mix based on partner
    if partner == "Michael Torres":
        mix = SENIOR_HEAVY_MIX
    else:
        mix = BALANCED_MIX

    # Calculate how many of each seniority to staff
    staffing_plan = []
    remaining = headcount
    for seniority, proportion in mix:
        count = max(0, round(headcount * proportion))
        if count > remaining:
            count = remaining
        staffing_plan.append((seniority, count))
        remaining -= count
    # Distribute any remaining to mid-levels
    if remaining > 0:
        staffing_plan.append(("Consultant", remaining))

    # The effective billing rate per seat on a fixed-price contract
    effective_billing_rate = compute_project_billing_rate(
        None, contract_val, headcount, duration_weeks
    )

    project_employees = set()

    for seniority, count in staffing_plan:
        for _ in range(count):
            emp = pick_employee(seniority, project_employees)
            if emp is None:
                continue

            emp_id = emp["employee_id"]
            project_employees.add(emp_id)

            # Use the employee's actual cost rate
            cost_rate = emp["cost_rate"] or 100.0
            # Billing rate on this project is constrained by the contract
            billing_rate = effective_billing_rate

            # Staffing margin: (billing - cost) / billing * 100
            if billing_rate > 0:
                margin = round((billing_rate - cost_rate) / billing_rate * 100, 1)
            else:
                margin = 0.0

            hours_per_week = round(random.uniform(32, 42), 1)
            role = random.choice(ROLES_BY_SENIORITY.get(emp["seniority_level"] or seniority, ["Consultant"]))

            # Assignment dates
            assign_start = proj_start + timedelta(days=random.randint(0, 14))
            assign_end = proj_end

            emp_type = emp["employee_type"] or "FTE"

            staffing_records.append((
                staffing_id, proj_id, emp_id, emp["full_name"],
                role, emp["seniority_level"] or seniority,
                hours_per_week, round(billing_rate, 2), cost_rate, margin,
                assign_start, assign_end, True, emp_type
            ))
            staffing_id += 1

print(f"Generated {len(staffing_records)} staffing assignments")

# Show Michael Torres's project staffing
torres_projects = [p["project_id"] for p in projects if p["partner_name"] == "Michael Torres"]
torres_staff = [s for s in staffing_records if s[1] in torres_projects]
print(f"\nMichael Torres's assignments: {len(torres_staff)}")
for s in torres_staff[:8]:
    print(f"  Project {s[1]} | {s[3]} | {s[5]} | billing: ${s[7]}/hr | cost: ${s[8]}/hr | margin: {s[9]}%")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 4: Write to table

# COMMAND ----------

from pyspark.sql.types import (
    StructType, StructField, IntegerType, StringType,
    DoubleType, DateType, BooleanType
)

schema = StructType([
    StructField("staffing_id", IntegerType()),
    StructField("project_id", IntegerType()),
    StructField("employee_id", IntegerType()),
    StructField("employee_name", StringType()),
    StructField("role_on_project", StringType()),
    StructField("seniority_level", StringType()),
    StructField("hours_per_week", DoubleType()),
    StructField("billing_rate", DoubleType()),
    StructField("cost_rate", DoubleType()),
    StructField("staffing_margin", DoubleType()),
    StructField("start_date", DateType()),
    StructField("end_date", DateType()),
    StructField("is_active", BooleanType()),
    StructField("employee_type", StringType()),
])

# Add missing column to existing table (ACLs block automatic schema migration)
try:
    spark.sql(f"ALTER TABLE {STAFFING_TABLE} ADD COLUMNS (employee_type STRING)")
except Exception:
    pass  # Column already exists

df_staffing = spark.createDataFrame(staffing_records, schema)
df_staffing.write.mode("overwrite").saveAsTable(STAFFING_TABLE)

print(f"Wrote {df_staffing.count()} staffing records to {STAFFING_TABLE}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 5: Verify - Senior-heavy detection

# COMMAND ----------

display(spark.sql(f"""
SELECT p.partner_name, p.project_name,
       s.seniority_level, COUNT(*) as headcount,
       ROUND(AVG(s.staffing_margin), 1) as avg_seat_margin,
       ROUND(AVG(s.cost_rate), 0) as avg_cost_rate
FROM {STAFFING_TABLE} s
JOIN {PROJECTS_TABLE} p ON s.project_id = p.project_id
WHERE p.partner_name = 'Michael Torres'
GROUP BY p.partner_name, p.project_name, s.seniority_level
ORDER BY p.project_name, s.seniority_level
"""))

# COMMAND ----------

# Compare Torres vs other partners
display(spark.sql(f"""
SELECT p.partner_name,
       COUNT(DISTINCT p.project_id) as projects,
       ROUND(AVG(s.staffing_margin), 1) as avg_seat_margin,
       ROUND(SUM(CASE WHEN s.seniority_level IN ('Principal', 'Senior Manager') THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) as pct_senior,
       ROUND(AVG(p.actual_margin), 1) as avg_project_margin
FROM {STAFFING_TABLE} s
JOIN {PROJECTS_TABLE} p ON s.project_id = p.project_id
WHERE p.status = 'Active'
GROUP BY p.partner_name
ORDER BY avg_seat_margin ASC
"""))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Done
# MAGIC `project_staffing_cfo` created. Michael Torres's projects show 60%+ senior staffing
# MAGIC with per-seat margins significantly below the balanced-mix partners.
# MAGIC
# MAGIC Next: Run `04_modify_rfp_extract_structured_cfo` to add pipeline status data.