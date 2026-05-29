# Databricks notebook source
# MAGIC %md
# MAGIC # 02 - Create projects_cfo Table
# MAGIC
# MAGIC Creates the `projects_cfo` table with active project data including:
# MAGIC - Project financials (contract value, billed revenue, costs, margins)
# MAGIC - Partner assignments and regional data
# MAGIC - Margin targets vs actuals (some projects intentionally below target to support demo narrative)
# MAGIC
# MAGIC **Demo narrative**: Michael Torres's 3 NY projects all have margins well below the 35% target
# MAGIC due to senior-heavy staffing.
# MAGIC
# MAGIC **Prerequisite**: Run `01_modify_employees_cfo` first.

# COMMAND ----------

dbutils.widgets.text("catalog", "financial_services")
dbutils.widgets.text("schema", "billable_brilliance")
CATALOG = dbutils.widgets.get("catalog")
SCHEMA = dbutils.widgets.get("schema")
TABLE = f"{CATALOG}.{SCHEMA}.projects_cfo"

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 1: Create the table

# COMMAND ----------

spark.sql(f"""
CREATE TABLE IF NOT EXISTS {TABLE} (
    project_id INT,
    project_name STRING,
    client_name STRING,
    partner_name STRING,
    region STRING,
    office STRING,
    industry STRING,
    practice_area STRING,
    status STRING,
    contract_value DOUBLE,
    start_date DATE,
    end_date DATE,
    margin_target DOUBLE,
    actual_margin DOUBLE,
    total_billed_revenue DOUBLE,
    total_costs DOUBLE,
    staffed_headcount INT,
    rfp_id INT,
    required_skills ARRAY<STRING>
)
USING DELTA
COMMENT 'Active and completed projects with financial data and required skill sets. Required_skills uses the same vocabulary as employees_cfo.skills for join compatibility.'
""")

print(f"Table {TABLE} created (or already exists).")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 2: Generate project data
# MAGIC
# MAGIC Mix of projects across partners/regions. Michael Torres's projects are intentionally
# MAGIC staffed senior-heavy with margins 18-24% vs 35% target.

# COMMAND ----------

from datetime import date, timedelta
import random

random.seed(42)

# Partners pool - Michael Torres is the demo focus
partners = [
    ("Michael Torres", "New York", "AMER"),
    ("Michael Torres", "New York", "AMER"),
    ("Michael Torres", "New York", "AMER"),
    ("Linda Patel", "Chicago", "AMER"),
    ("Linda Patel", "Chicago", "AMER"),
    ("David Kim", "San Francisco", "AMER"),
    ("David Kim", "San Francisco", "AMER"),
    ("Jennifer Liu", "Boston", "AMER"),
    ("Angela Reeves", "Dallas", "AMER"),
    ("Angela Reeves", "Miami", "AMER"),
    ("Thomas Whitfield", "Seattle", "AMER"),
    ("Karen Yamamoto", "London", "EMEA"),
    ("Karen Yamamoto", "London", "EMEA"),
    ("James Okafor", "Frankfurt", "EMEA"),
    ("Diana Cheng", "Singapore", "APAC"),
    ("Diana Cheng", "Tokyo", "APAC"),
]

industries = ["Financial Services", "Healthcare", "Retail", "Manufacturing",
              "Technology", "Media", "Telecom", "Public Sector", "Energy"]

practice_areas = ["Strategy", "Technology", "Tax", "Audit",
                  "Operations", "Product", "Modernization", "Accounting"]

# Skill vocabulary (matches employees_cfo.skills)
# Maps industry to likely required skills
INDUSTRY_SKILLS = {
    "Healthcare":          ["Healthcare SME", "Data Engineering", "Python", "Project Management"],
    "Financial Services":  ["FINS SME", "SQL", "Python", "Accounting SME"],
    "Retail":              ["Data Engineering", "Python", "Excel", "Project Management"],
    "Manufacturing":       ["Data Engineering", "Python", "Excel", "Project Management"],
    "Technology":          ["AI", "Python", "Data Engineering", "SQL"],
    "Media":               ["Data Engineering", "Python", "Excel", "Project Management"],
    "Telecom":             ["Data Engineering", "Python", "SQL", "Project Management"],
    "Public Sector":       ["Audit SME", "Excel", "Project Management", "Accounting SME"],
    "Energy":              ["Data Engineering", "Python", "Excel", "FINS SME"],
}

# Additional skills that can be added based on practice area
PRACTICE_SKILLS = {
    "Tax":            ["Tax SME", "Accounting SME"],
    "Audit":          ["Audit SME", "Accounting SME"],
    "Accounting":     ["Accounting SME", "FINS SME"],
    "Technology":     ["AI", "Data Engineering"],
    "Strategy":       ["Project Management"],
    "Operations":     ["Excel", "Project Management"],
    "Product":        ["AI", "Python"],
    "Modernization":  ["Data Engineering", "Python"],
}

def generate_project_skills(industry, practice, project_id):
    """Generate required_skills array for a project based on industry and practice."""
    skills = set(INDUSTRY_SKILLS.get(industry, ["Python", "Excel", "Project Management"]))
    # Add practice-area skills
    for s in PRACTICE_SKILLS.get(practice, []):
        skills.add(s)
    # Torres's projects specifically require scarce skills
    if project_id == 1:  # Apex Digital Transformation (Healthcare)
        skills.update(["AI", "Healthcare SME"])
    elif project_id == 2:  # Meridian Cloud Migration (Financial Services)
        skills.update(["SQL", "FINS SME"])
    elif project_id == 3:  # NovaCorp Data Platform (Manufacturing)
        skills.update(["AI", "Tax SME"])
    # Ensure 3-6 skills
    skills = list(skills)
    if len(skills) > 6:
        skills = random.sample(skills, 6)
    return sorted(skills)

project_templates = [
    ("Digital Transformation", 2200000, 3600000, 20, 32),
    ("Cloud Migration", 1200000, 2200000, 14, 24),
    ("Data Platform Build", 1600000, 2800000, 18, 28),
    ("ERP Integration", 1800000, 3200000, 24, 36),
    ("AI/ML Implementation", 1400000, 2600000, 16, 24),
    ("Cybersecurity Assessment", 600000, 1200000, 8, 14),
    ("Analytics Modernization", 900000, 1800000, 12, 20),
    ("Process Automation", 800000, 1600000, 10, 18),
    ("Regulatory Compliance", 700000, 1400000, 10, 16),
    ("Customer Experience", 1000000, 2000000, 14, 22),
]

today = date.today()

projects = []
project_id = 1

for i, (partner, office, region) in enumerate(partners):
    template = project_templates[i % len(project_templates)]
    base_name, val_min, val_max, dur_min, dur_max = template

    contract_value = round(random.uniform(val_min, val_max), -3)
    duration_weeks = random.randint(dur_min, dur_max)
    start_date = today - timedelta(weeks=random.randint(4, 20))
    end_date = start_date + timedelta(weeks=duration_weeks)
    industry = random.choice(industries)
    practice = random.choice(practice_areas)

    # Status: most active, a few completed
    if end_date < today:
        status = "Complete"
    elif random.random() < 0.08:
        status = "On Hold"
    else:
        status = "Active"

    margin_target = 35.0  # firm standard

    # Michael Torres's projects: deliberately low margins (18-24%) = senior-heavy staffing
    if partner == "Michael Torres":
        actual_margin = round(random.uniform(18.0, 24.0), 1)
        # Specific project names for the demo narrative
        if project_id == 1:
            base_name = "Apex Digital Transformation"
            industry = "Healthcare"
            contract_value = 2800000
            duration_weeks = 24
        elif project_id == 2:
            base_name = "Meridian Cloud Migration"
            industry = "Financial Services"
            contract_value = 1600000
            duration_weeks = 16
        elif project_id == 3:
            base_name = "NovaCorp Data Platform"
            industry = "Manufacturing"
            contract_value = 2100000
            duration_weeks = 20
        client_name = base_name.split(" ")[0] + " " + random.choice(["Systems", "Corp", "Industries", "Group", "Partners"])
        if project_id == 1:
            client_name = "Apex Healthcare Systems"
        elif project_id == 2:
            client_name = "Meridian Financial Group"
        elif project_id == 3:
            client_name = "NovaCorp Industries"
    else:
        # Other partners: mix of healthy and slightly underperforming
        if random.random() < 0.3:
            actual_margin = round(random.uniform(26.0, 33.0), 1)  # slightly below target
        else:
            actual_margin = round(random.uniform(33.0, 42.0), 1)  # at or above target

        clients = ["Pinnacle Retail Corp", "Horizon Insurance Partners", "Atlas Manufacturing Inc.",
                    "Vanguard Logistics", "Sterling Media Group", "Orion Energy", "Summit Financial",
                    "BlueCross Health", "Pacific Telecom", "Continental Auto", "Phoenix Biotech",
                    "Global Consulting Group", "TechVenture Inc.", "Aether Analytics",
                    "Cascade Systems", "Metro Transit Authority"]
        client_name = clients[i % len(clients)]
        base_name = f"{client_name.split(' ')[0]} {base_name}"

    # Compute financials
    weeks_elapsed = max(1, (today - start_date).days // 7)
    total_weeks = max(1, duration_weeks)
    progress = min(weeks_elapsed / total_weeks, 1.0)

    total_billed_revenue = round(contract_value * progress * random.uniform(0.85, 1.05), -2)
    total_costs = round(total_billed_revenue * (1 - actual_margin / 100), -2)
    staffed_headcount = random.randint(4, 15)

    req_skills = generate_project_skills(industry, practice, project_id)

    projects.append((
        project_id, base_name, client_name, partner, region, office,
        industry, practice, status, contract_value, start_date, end_date,
        margin_target, actual_margin, total_billed_revenue, total_costs,
        staffed_headcount, None,  # rfp_id linked later
        req_skills
    ))
    project_id += 1

print(f"Generated {len(projects)} projects")
for p in projects[:5]:
    print(f"  {p[1]} | {p[3]} | margin: {p[13]}% | skills: {p[18]}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 3: Write to table

# COMMAND ----------

from pyspark.sql.types import (
    StructType, StructField, IntegerType, StringType,
    DoubleType, DateType, ArrayType
)

schema = StructType([
    StructField("project_id", IntegerType()),
    StructField("project_name", StringType()),
    StructField("client_name", StringType()),
    StructField("partner_name", StringType()),
    StructField("region", StringType()),
    StructField("office", StringType()),
    StructField("industry", StringType()),
    StructField("practice_area", StringType()),
    StructField("status", StringType()),
    StructField("contract_value", DoubleType()),
    StructField("start_date", DateType()),
    StructField("end_date", DateType()),
    StructField("margin_target", DoubleType()),
    StructField("actual_margin", DoubleType()),
    StructField("total_billed_revenue", DoubleType()),
    StructField("total_costs", DoubleType()),
    StructField("staffed_headcount", IntegerType()),
    StructField("rfp_id", IntegerType()),
    StructField("required_skills", ArrayType(StringType())),
])

df_projects = spark.createDataFrame(projects, schema)

# Overwrite to ensure clean state
df_projects.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(TABLE)

print(f"Wrote {df_projects.count()} projects to {TABLE}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 4: Verify

# COMMAND ----------

display(spark.sql(f"""
SELECT partner_name, COUNT(*) as projects,
       ROUND(AVG(actual_margin), 1) as avg_margin,
       ROUND(SUM(contract_value), 0) as total_contract_value
FROM {TABLE}
WHERE status = 'Active'
GROUP BY partner_name
ORDER BY avg_margin ASC
"""))

# COMMAND ----------

display(spark.sql(f"SELECT * FROM {TABLE} WHERE partner_name = 'Michael Torres'"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Done
# MAGIC `projects_cfo` created with 16 projects across partners/regions.
# MAGIC Michael Torres's 3 projects show margins of 18-24% vs 35% target.
# MAGIC
# MAGIC Next: Run `03_create_project_staffing_cfo` to staff these projects.