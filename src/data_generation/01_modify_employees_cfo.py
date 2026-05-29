# Databricks notebook source
# MAGIC %md
# MAGIC # 01 - Modify employees_cfo Table
# MAGIC
# MAGIC Adds new columns to the existing `employees_cfo` table:
# MAGIC - `seniority_level` - Partner through Associate hierarchy
# MAGIC - `employee_type` - FTE, Contractor, or Admin
# MAGIC - `billing_rate` / `cost_rate` - Hourly rates for margin calculations
# MAGIC - `is_available` / `bench_start_date` - Bench status
# MAGIC - `utilization_current` - Current month utilization %
# MAGIC - `career_advisor` - Advisor name for staffing requests
# MAGIC
# MAGIC **Run this first** - other notebooks depend on this data.

# COMMAND ----------

dbutils.widgets.text("catalog", "financial_services")
dbutils.widgets.text("schema", "billable_brilliance")
CATALOG = dbutils.widgets.get("catalog")
SCHEMA = dbutils.widgets.get("schema")
TABLE = f"{CATALOG}.{SCHEMA}.employees_cfo"

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 1: Inspect existing data

# COMMAND ----------

df_existing = spark.sql(f"SELECT * FROM {TABLE} LIMIT 5")
display(df_existing)
print(f"Total rows: {spark.sql(f'SELECT COUNT(*) FROM {TABLE}').collect()[0][0]}")
print(f"Columns: {df_existing.columns}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 2: Check which columns already exist and add missing ones

# COMMAND ----------

existing_cols = [c.col_name for c in spark.sql(f"DESCRIBE {TABLE}").collect()]
print(f"Existing columns: {existing_cols}")

new_columns = {
    "seniority_level": "STRING",
    "employee_type": "STRING",
    "billing_rate": "DOUBLE",
    "cost_rate": "DOUBLE",
    "is_available": "BOOLEAN",
    "bench_start_date": "DATE",
    "utilization_current": "DOUBLE",
    "career_advisor": "STRING",
}

for col_name, col_type in new_columns.items():
    if col_name not in existing_cols:
        spark.sql(f"ALTER TABLE {TABLE} ADD COLUMN {col_name} {col_type}")
        print(f"Added column: {col_name} ({col_type})")
    else:
        print(f"Column already exists: {col_name}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 3: Map positions to seniority levels and generate rates

# COMMAND ----------

import random
from datetime import date, timedelta

random.seed(42)

# Map position keywords to seniority levels
SENIORITY_MAP = {
    "partner": "Partner",
    "principal": "Principal",
    "senior manager": "Senior Manager",
    "director": "Senior Manager",
    "manager": "Manager",
    "senior associate": "Senior Consultant",
    "senior consultant": "Senior Consultant",
    "senior analyst": "Senior Consultant",
    "senior": "Senior Consultant",
    "associate": "Consultant",
    "consultant": "Consultant",
    "analyst": "Consultant",
    "junior": "Associate",
    "intern": "Associate",
}

# Rate ranges by seniority: (billing_min, billing_max, cost_min, cost_max)
RATE_RANGES = {
    "Partner":            (450, 600, 250, 350),
    "Principal":          (350, 450, 180, 250),
    "Senior Manager":     (280, 350, 150, 200),
    "Manager":            (220, 280, 120, 160),
    "Senior Consultant":  (180, 220, 90, 120),
    "Consultant":         (140, 180, 70, 95),
    "Associate":          (100, 140, 50, 70),
}

# Career advisor pool
CAREER_ADVISORS = [
    "Michael Torres", "Linda Patel", "David Kim", "Jennifer Liu",
    "Robert Nguyen", "Sarah Martinez", "Chris Anderson", "Angela Reeves",
    "Thomas Whitfield", "Karen Yamamoto", "James Okafor", "Diana Cheng",
]

def classify_seniority(position: str) -> str:
    """Map a position title to a seniority level."""
    if not position:
        return "Consultant"
    pos_lower = position.lower().strip()
    for keyword, level in SENIORITY_MAP.items():
        if keyword in pos_lower:
            return level
    return "Consultant"  # default

def random_rate(range_tuple):
    """Generate a random rate within a range, rounded to nearest 5."""
    val = random.uniform(range_tuple[0], range_tuple[1])
    return round(val / 5) * 5

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 4: Read all employees and compute new column values

# COMMAND ----------

employees = spark.sql(f"SELECT employee_id, position FROM {TABLE}").collect()
print(f"Processing {len(employees)} employees...")

today = date.today()
updates = []

for emp in employees:
    emp_id = emp["employee_id"]
    position = emp["position"] or ""

    seniority = classify_seniority(position)
    rates = RATE_RANGES[seniority]
    billing_rate = random_rate((rates[0], rates[1]))
    cost_rate = random_rate((rates[2], rates[3]))

    # Employee type: Partners are always FTE, small % are contractors or admin
    if seniority == "Partner":
        emp_type = "FTE"
    elif random.random() < 0.12:
        emp_type = "Contractor"
    elif random.random() < 0.03:
        emp_type = "Admin"
    else:
        emp_type = "FTE"

    # Availability: ~20% of non-partners are on bench
    if seniority == "Partner":
        is_available = False
        bench_start = None
    elif random.random() < 0.20:
        is_available = True
        bench_start = today - timedelta(days=random.randint(1, 45))
    else:
        is_available = False
        bench_start = None

    # Utilization: varies by seniority (partners lower, associates higher)
    util_base = {
        "Partner": 55, "Principal": 65, "Senior Manager": 72,
        "Manager": 78, "Senior Consultant": 82, "Consultant": 85, "Associate": 88
    }
    if is_available:
        utilization = round(random.uniform(0, 15), 1)
    else:
        base = util_base.get(seniority, 80)
        utilization = round(random.uniform(base - 12, min(base + 10, 98)), 1)

    advisor = random.choice(CAREER_ADVISORS)

    updates.append((emp_id, seniority, emp_type, billing_rate, cost_rate,
                     is_available, bench_start, utilization, advisor))

print(f"Prepared {len(updates)} update records")
print(f"Sample: {updates[0]}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 5: Apply updates via temporary table merge

# COMMAND ----------

from pyspark.sql.types import StructType, StructField, IntegerType, StringType, DoubleType, BooleanType, DateType

schema = StructType([
    StructField("employee_id", IntegerType()),
    StructField("seniority_level", StringType()),
    StructField("employee_type", StringType()),
    StructField("billing_rate", DoubleType()),
    StructField("cost_rate", DoubleType()),
    StructField("is_available", BooleanType()),
    StructField("bench_start_date", DateType()),
    StructField("utilization_current", DoubleType()),
    StructField("career_advisor", StringType()),
])

df_updates = spark.createDataFrame(updates, schema)
df_updates.createOrReplaceTempView("emp_updates")

print(f"Update DataFrame rows: {df_updates.count()}")
display(df_updates.limit(5))

# COMMAND ----------

spark.sql(f"""
MERGE INTO {TABLE} AS target
USING emp_updates AS source
ON target.employee_id = source.employee_id
WHEN MATCHED THEN UPDATE SET
    target.seniority_level = source.seniority_level,
    target.employee_type = source.employee_type,
    target.billing_rate = source.billing_rate,
    target.cost_rate = source.cost_rate,
    target.is_available = source.is_available,
    target.bench_start_date = source.bench_start_date,
    target.utilization_current = source.utilization_current,
    target.career_advisor = source.career_advisor
""")

print("MERGE complete.")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 6: Verify results

# COMMAND ----------

display(spark.sql(f"""
SELECT seniority_level, employee_type,
       COUNT(*) as count,
       ROUND(AVG(billing_rate), 0) as avg_billing,
       ROUND(AVG(cost_rate), 0) as avg_cost,
       ROUND(AVG(utilization_current), 1) as avg_util,
       SUM(CASE WHEN is_available THEN 1 ELSE 0 END) as on_bench
FROM {TABLE}
GROUP BY seniority_level, employee_type
ORDER BY seniority_level, employee_type
"""))

# COMMAND ----------

display(spark.sql(f"SELECT * FROM {TABLE} LIMIT 10"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 7: Update skills array with Business/Technical categories
# MAGIC
# MAGIC Replace existing skills with new categorized skills:
# MAGIC - **Business**: Tax SME, Healthcare SME, FINS SME, Audit SME, Accounting SME
# MAGIC - **Technical**: SQL, Python, Data Engineering, AI, Excel, Project Management
# MAGIC
# MAGIC Skill distribution creates the right heatmap visual:
# MAGIC - Abundant skills (30-55% of employees): Python, Data Engineering, Excel, PM, FINS SME, Audit SME, Accounting SME
# MAGIC - Scarce skills (4-8% of employees): AI, Tax SME, SQL, Healthcare SME
# MAGIC - Associates get more basic/technical skills; Partners/Principals get more business SME

# COMMAND ----------

import random

random.seed(99)  # Different seed from earlier steps to avoid correlation

# Skill pools with assignment probabilities by seniority
# Format: (skill_name, {seniority: probability})
ABUNDANT_SKILLS = [
    ("Python",             {"Partner": 0.15, "Principal": 0.25, "Senior Manager": 0.35, "Manager": 0.40, "Senior Consultant": 0.50, "Consultant": 0.55, "Associate": 0.55}),
    ("Data Engineering",   {"Partner": 0.10, "Principal": 0.20, "Senior Manager": 0.30, "Manager": 0.35, "Senior Consultant": 0.45, "Consultant": 0.50, "Associate": 0.45}),
    ("Excel",              {"Partner": 0.20, "Principal": 0.30, "Senior Manager": 0.40, "Manager": 0.50, "Senior Consultant": 0.50, "Consultant": 0.55, "Associate": 0.60}),
    ("Project Management", {"Partner": 0.35, "Principal": 0.40, "Senior Manager": 0.45, "Manager": 0.50, "Senior Consultant": 0.40, "Consultant": 0.35, "Associate": 0.45}),
    ("FINS SME",           {"Partner": 0.40, "Principal": 0.35, "Senior Manager": 0.30, "Manager": 0.28, "Senior Consultant": 0.22, "Consultant": 0.18, "Associate": 0.12}),
    ("Audit SME",          {"Partner": 0.35, "Principal": 0.30, "Senior Manager": 0.28, "Manager": 0.25, "Senior Consultant": 0.20, "Consultant": 0.18, "Associate": 0.10}),
    ("Accounting SME",     {"Partner": 0.30, "Principal": 0.28, "Senior Manager": 0.25, "Manager": 0.25, "Senior Consultant": 0.22, "Consultant": 0.20, "Associate": 0.15}),
]

SCARCE_SKILLS = [
    ("AI",                 {"Partner": 0.10, "Principal": 0.08, "Senior Manager": 0.07, "Manager": 0.06, "Senior Consultant": 0.08, "Consultant": 0.09, "Associate": 0.06}),
    ("Tax SME",            {"Partner": 0.10, "Principal": 0.08, "Senior Manager": 0.07, "Manager": 0.06, "Senior Consultant": 0.07, "Consultant": 0.06, "Associate": 0.05}),
    ("SQL",                {"Partner": 0.08, "Principal": 0.07, "Senior Manager": 0.07, "Manager": 0.07, "Senior Consultant": 0.09, "Consultant": 0.10, "Associate": 0.07}),
    ("Healthcare SME",     {"Partner": 0.10, "Principal": 0.08, "Senior Manager": 0.07, "Manager": 0.06, "Senior Consultant": 0.07, "Consultant": 0.06, "Associate": 0.05}),
]

ALL_SKILLS = ABUNDANT_SKILLS + SCARCE_SKILLS

# Read all employees with their seniority
emp_skills_data = spark.sql(f"SELECT employee_id, seniority_level FROM {TABLE}").collect()
print(f"Updating skills for {len(emp_skills_data)} employees...")

skills_updates = []
for emp in emp_skills_data:
    emp_id = emp["employee_id"]
    seniority = emp["seniority_level"] or "Consultant"

    assigned_skills = []
    for skill_name, probs in ALL_SKILLS:
        prob = probs.get(seniority, 0.10)
        if random.random() < prob:
            assigned_skills.append(skill_name)

    # Ensure every employee has at least 2 skills
    if len(assigned_skills) < 2:
        # Pick from abundant skills
        fallback_pool = [s[0] for s in ABUNDANT_SKILLS if s[0] not in assigned_skills]
        random.shuffle(fallback_pool)
        while len(assigned_skills) < 2 and fallback_pool:
            assigned_skills.append(fallback_pool.pop())

    skills_updates.append([emp_id, seniority, assigned_skills])

# Post-processing: guarantee every seniority×skill cell has at least 1 employee
# Group employees by seniority
from collections import defaultdict
emp_by_sen = defaultdict(list)
for idx, entry in enumerate(skills_updates):
    emp_by_sen[entry[1]].append(idx)

all_skill_names = [s[0] for s in ALL_SKILLS]
all_seniorities = ["Partner", "Principal", "Senior Manager", "Manager", "Senior Consultant", "Consultant", "Associate"]

for sen in all_seniorities:
    for skill_name in all_skill_names:
        # Count how many employees of this seniority have this skill
        has_skill = [idx for idx in emp_by_sen[sen] if skill_name in skills_updates[idx][2]]
        if len(has_skill) == 0 and len(emp_by_sen[sen]) > 0:
            # Pick a random employee of this seniority and add the skill
            target_idx = random.choice(emp_by_sen[sen])
            skills_updates[target_idx][2].append(skill_name)
            print(f"  Patched: added '{skill_name}' to a {sen} (was missing)")

# Convert back to (emp_id, skills) tuples for DataFrame
skills_updates = [(entry[0], entry[2]) for entry in skills_updates]

# Show distribution preview
from collections import Counter
skill_counts = Counter()
for _, skills in skills_updates:
    for s in skills:
        skill_counts[s] += 1

print("\nSkill distribution across all employees:")
for skill, count in sorted(skill_counts.items(), key=lambda x: -x[1]):
    pct = count / len(skills_updates) * 100
    marker = "  ← SCARCE" if skill in ("AI", "Tax SME", "SQL", "Healthcare SME") else ""
    print(f"  {skill}: {count} ({pct:.1f}%){marker}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 8: Apply skills update via MERGE

# COMMAND ----------

from pyspark.sql.types import StructType, StructField, IntegerType, ArrayType, StringType

skills_schema = StructType([
    StructField("employee_id", IntegerType()),
    StructField("skills", ArrayType(StringType())),
])

df_skills = spark.createDataFrame(skills_updates, skills_schema)
df_skills.createOrReplaceTempView("skills_updates")

print(f"Skills update DataFrame: {df_skills.count()} rows")
display(df_skills.limit(5))

# COMMAND ----------

spark.sql(f"""
MERGE INTO {TABLE} AS target
USING skills_updates AS source
ON target.employee_id = source.employee_id
WHEN MATCHED THEN UPDATE SET
    target.skills = source.skills
""")

print("Skills MERGE complete.")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 9: Verify skills heatmap data

# COMMAND ----------

# Check skill distribution by seniority (this is what the heatmap will show)
display(spark.sql(f"""
SELECT skill, e.seniority_level, COUNT(*) as headcount
FROM {TABLE} e
LATERAL VIEW EXPLODE(SPLIT(TRIM(BOTH '[]' FROM e.skills), ', ')) AS skill
WHERE e.seniority_level IS NOT NULL AND e.employee_type = 'FTE'
GROUP BY skill, e.seniority_level
ORDER BY skill, e.seniority_level
"""))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Done
# MAGIC `employees_cfo` now has seniority, rates, availability, utilization, career advisor data,
# MAGIC AND updated skills with Business/Technical categories.
# MAGIC Scarce skills (AI, Tax SME, SQL, Healthcare SME) will appear red in the heatmap.
# MAGIC
# MAGIC Next: Run `02_create_projects_cfo` to create the projects table.