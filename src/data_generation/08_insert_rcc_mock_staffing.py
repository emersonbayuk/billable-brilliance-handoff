# Databricks notebook source
# MAGIC %md
# MAGIC # 08 - Insert RCC Mock Staffing Data
# MAGIC
# MAGIC Inserts the exact employees and staffing assignments from the Resource Command Center
# MAGIC mock data into the real tables so the RCC can query real data that matches the demo narrative.
# MAGIC
# MAGIC **Tables modified:**
# MAGIC - `employees_cfo` — INSERT new employees (IDs 1001+)
# MAGIC - `project_staffing_cfo` — DELETE existing staffing for projects 1-3, INSERT mock staffing (IDs 1001+)
# MAGIC
# MAGIC **Does NOT modify:** notebooks 01-07 or any other existing data outside projects 1-3 staffing.
# MAGIC
# MAGIC **Run this once** on a cluster in e2-demo-west.

# COMMAND ----------

dbutils.widgets.text("catalog", "financial_services")
dbutils.widgets.text("schema", "billable_brilliance")
CATALOG = dbutils.widgets.get("catalog")
SCHEMA = dbutils.widgets.get("schema")
EMPLOYEES_TABLE = f"{CATALOG}.{SCHEMA}.employees_cfo"
STAFFING_TABLE = f"{CATALOG}.{SCHEMA}.project_staffing_cfo"

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 1: Add "Principal" seniority level support
# MAGIC The mock data uses "Principal" which doesn't exist in the current data. No schema change needed — just a new value.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 2: Insert mock employees into employees_cfo
# MAGIC These are the ~24 employees referenced in MOCK_STAFFING for projects P001, P002, P003.
# MAGIC Using employee_id starting at 1001 to avoid conflicts with existing data.

# COMMAND ----------

mock_employees = [
    # ===== P001 Staffing (8 employees) =====
    (1001, "James Richardson", "Principal Architect", "Technology", "New York", "AMER", "['Cloud Architecture', 'AWS', 'Solution Design', 'Enterprise Architecture']", "Principal", "FTE", 210, 380, False, None, 95.0, "Michael Torres"),
    (1002, "Karen Liu", "Senior Technical Lead", "Technology", "New York", "AMER", "['Technical Leadership', 'Python', 'Cloud', 'System Design']", "Senior Manager", "FTE", 175, 315, False, None, 92.0, "Michael Torres"),
    (1003, "Robert Chen", "Senior Developer", "Technology", "New York", "AMER", "['Java', 'Python', 'Cloud Architecture', 'Microservices']", "Senior Manager", "FTE", 175, 290, False, None, 90.0, "Michael Torres"),
    (1004, "Anita Patel", "Developer", "Technology", "New York", "AMER", "['Python', 'React', 'SQL', 'Data Pipelines']", "Consultant", "FTE", 175, 82, False, None, 78.0, "Sarah Mitchell"),
    (1005, "David Okafor", "Data Engineer", "Data & Analytics", "New York", "AMER", "['Data Engineering', 'Spark', 'SQL', 'Python']", "Consultant", "FTE", 175, 78, False, None, 80.0, "Sarah Mitchell"),
    (1006, "Maya Santos", "Analyst", "Data & Analytics", "New York", "AMER", "['Data Analysis', 'Python', 'SQL', 'Tableau']", "Senior Consultant", "FTE", 175, 105, False, None, 82.0, "Linda Patel"),
    (1007, "Tom Eriksson", "QA Lead", "Technology", "New York", "AMER", "['Quality Assurance', 'Selenium', 'Python', 'CI/CD']", "Senior Consultant", "FTE", 175, 110, False, None, 75.0, "Linda Patel"),
    (1008, "Lisa Park", "Project Coordinator", "Operations", "New York", "AMER", "['Project Management', 'Agile', 'Jira', 'Reporting']", "Associate", "FTE", 175, 55, False, None, 70.0, "Sarah Mitchell"),

    # ===== P002 Staffing (6 employees) =====
    (1009, "William Foster", "Cloud Architect", "Cloud & Infrastructure", "New York", "AMER", "['Cloud Architecture', 'AWS', 'Azure', 'Terraform']", "Principal", "FTE", 167, 400, False, None, 96.0, "Michael Torres"),
    (1010, "Elena Vasquez", "Migration Lead", "Cloud & Infrastructure", "New York", "AMER", "['Cloud Migration', 'AWS', 'Infrastructure', 'Team Leadership']", "Senior Manager", "FTE", 167, 310, False, None, 88.0, "Michael Torres"),
    (1011, "Priya Kapoor", "Cloud Engineer", "Cloud & Infrastructure", "New York", "AMER", "['AWS', 'Terraform', 'Python', 'Kubernetes']", "Consultant", "FTE", 167, 85, False, None, 76.0, "Linda Patel"),
    (1012, "Marcus Chen", "DevOps Engineer", "Cloud & Infrastructure", "New York", "AMER", "['DevOps', 'Docker', 'Kubernetes', 'CI/CD']", "Consultant", "FTE", 167, 78, False, None, 78.0, "Linda Patel"),
    (1013, "Aisha Khan", "Analyst", "Data & Analytics", "New York", "AMER", "['Data Analysis', 'SQL', 'Python', 'Power BI']", "Senior Consultant", "FTE", 167, 108, False, None, 74.0, "Sarah Mitchell"),
    (1014, "Noah Williams", "Junior Developer", "Technology", "New York", "AMER", "['Python', 'JavaScript', 'SQL', 'React']", "Associate", "FTE", 167, 52, False, None, 65.0, "Sarah Mitchell"),

    # ===== P003 Staffing (10 employees) =====
    (1015, "Rachel Foster", "Data Architect", "Data & Analytics", "New York", "AMER", "['Data Architecture', 'Databricks', 'Spark', 'Data Modeling']", "Principal", "FTE", 131, 360, False, None, 94.0, "Michael Torres"),
    (1016, "Jordan Blake", "Platform Lead", "Technology", "New York", "AMER", "['Platform Engineering', 'Databricks', 'Python', 'ML']", "Senior Manager", "FTE", 131, 300, False, None, 90.0, "Michael Torres"),
    (1017, "Sarah Chen", "Data Engineer", "Data & Analytics", "New York", "AMER", "['Data Engineering', 'Spark', 'Python', 'SQL']", "Senior Consultant", "FTE", 131, 105, False, None, 82.0, "Linda Patel"),
    (1018, "James Kowalski", "Data Engineer", "Data & Analytics", "New York", "AMER", "['Data Engineering', 'Databricks', 'Python', 'ETL']", "Senior Consultant", "FTE", 131, 110, False, None, 80.0, "Linda Patel"),
    (1019, "Wei Liu", "ML Engineer", "Data & Analytics", "New York", "AMER", "['Machine Learning', 'Python', 'MLflow', 'Spark']", "Consultant", "FTE", 131, 82, False, None, 78.0, "Sarah Mitchell"),
    (1020, "Sophie Dubois", "Analytics Specialist", "Data & Analytics", "New York", "AMER", "['Analytics', 'Python', 'SQL', 'Data Visualization']", "Consultant", "FTE", 131, 78, False, None, 76.0, "Sarah Mitchell"),
    (1021, "Kevin Okafor", "Developer", "Technology", "New York", "AMER", "['Python', 'Java', 'REST APIs', 'SQL']", "Consultant", "FTE", 131, 80, False, None, 74.0, "Linda Patel"),
    (1022, "Yuki Tanaka", "QA Engineer", "Technology", "New York", "AMER", "['QA', 'Python', 'Selenium', 'Test Automation']", "Consultant", "FTE", 131, 75, False, None, 72.0, "Linda Patel"),
    (1023, "Emma Richardson", "Business Analyst", "Operations", "New York", "AMER", "['Business Analysis', 'Requirements', 'Agile', 'SQL']", "Associate", "FTE", 131, 55, False, None, 68.0, "Sarah Mitchell"),
    (1024, "Aiden O'Brien", "DevOps Engineer", "Technology", "New York", "AMER", "['DevOps', 'Kubernetes', 'CI/CD', 'Terraform']", "Consultant", "FTE", 131, 78, False, None, 76.0, "Linda Patel"),

    # ===== Swap Candidates — available on bench (15 employees, some overlap with slot candidates) =====
    (1025, "Priya Sharma", "Senior Cloud Architect", "Cloud & Infrastructure", "New York", "AMER", "['Cloud Architecture', 'AWS', 'Python', 'System Design']", "Senior Consultant", "FTE", 175, 105, True, "2026-02-15", 0.0, "Linda Patel"),
    # Note: Marcus Chen (1012) already inserted above — not available (staffed on P002)
    (1026, "Aisha Patel", "Senior DevOps Engineer", "Cloud & Infrastructure", "Chicago", "AMER", "['Architecture', 'Azure', 'Python', 'DevOps']", "Senior Consultant", "FTE", 175, 110, True, "2026-03-01", 0.0, "Sarah Mitchell"),
    (1027, "David Zhang", "Technical Lead", "Technology", "San Francisco", "AMER", "['Technical Leadership', 'Python', 'Spark', 'AWS']", "Senior Consultant", "FTE", 175, 108, True, "2026-02-20", 0.0, "Linda Patel"),
    (1028, "Nina Ivanova", "Data Pipeline Engineer", "Data & Analytics", "New York", "AMER", "['Python', 'SQL', 'Spark', 'Data Pipelines']", "Senior Consultant", "FTE", 175, 82, True, "2026-03-05", 0.0, "Sarah Mitchell"),
    (1029, "Chris Nakamura", "Full Stack Developer", "Technology", "San Francisco", "AMER", "['Python', 'Java', 'Microservices', 'Cloud']", "Consultant", "FTE", 175, 80, True, "2026-02-25", 0.0, "Linda Patel"),
    (1030, "Lauren O'Connell", "Solutions Architect", "Technology", "Boston", "AMER", "['Full Stack', 'Python', 'React', 'APIs']", "Senior Consultant", "FTE", 175, 105, True, "2026-03-10", 0.0, "Sarah Mitchell"),
    (1031, "Raj Patel", "Cloud Migration Specialist", "Cloud & Infrastructure", "New York", "AMER", "['AWS', 'Azure', 'Cloud Migration', 'Terraform']", "Senior Consultant", "FTE", 167, 112, True, "2026-02-10", 0.0, "Michael Torres"),
    (1032, "Carlos Mendez", "Cloud Engineer", "Cloud & Infrastructure", "Miami", "AMER", "['Cloud Migration', 'AWS', 'IaC', 'Python']", "Consultant", "FTE", 167, 82, True, "2026-03-01", 0.0, "Linda Patel"),
    (1033, "Lisa Johansson", "Cloud PM", "Operations", "New York", "AMER", "['Project Management', 'Cloud', 'Migration Planning']", "Senior Consultant", "FTE", 167, 108, True, "2026-02-20", 0.0, "Sarah Mitchell"),
    (1034, "Anna Kowalczyk", "Data Architect", "Data & Analytics", "Chicago", "AMER", "['Data Architecture', 'Spark', 'Databricks', 'Delta Lake']", "Senior Consultant", "FTE", 131, 108, True, "2026-02-15", 0.0, "Linda Patel"),
    (1035, "Maria Santos", "Data Modeler", "Data & Analytics", "New York", "AMER", "['Data Modeling', 'SQL', 'Databricks', 'Unity Catalog', 'Machine Learning', 'Python', 'MLflow', 'Spark']", "Senior Consultant", "FTE", 131, 105, True, "2026-03-01", 0.0, "Sarah Mitchell"),
    (1036, "Daniel Kim", "Platform Engineer", "Technology", "San Francisco", "AMER", "['Platform Engineering', 'Python', 'Spark', 'AWS', 'ML Engineering', 'Databricks', 'TensorFlow']", "Senior Consultant", "FTE", 131, 110, True, "2026-02-20", 0.0, "Linda Patel"),
    (1037, "Jessica Thompson", "Data Engineer", "Data & Analytics", "Boston", "AMER", "['Data Engineering', 'Python', 'SQL', 'Airflow', 'MLOps', 'Databricks', 'CI/CD']", "Senior Consultant", "FTE", 131, 82, True, "2026-03-05", 0.0, "Sarah Mitchell"),

    # ===== RFP Team Pre-filled Candidate (1 new person not yet inserted) =====
    (1038, "Ryan Foster", "Engagement Director", "Advisory", "New York", "AMER", "['Cloud Architecture', 'Program Delivery', 'Executive Stakeholder Management']", "Principal", "FTE", 215, 215, True, "2026-02-01", 0.0, "Michael Torres"),
]

# Build INSERT statements
for emp in mock_employees:
    eid, name, position, svc, loc, region, skills, seniority, emp_type, billing, cost, avail, bench, util, advisor = emp
    name_esc = name.replace("'", "''")
    pos_esc = position.replace("'", "''")
    advisor_esc = advisor.replace("'", "''")

    sql = f"""
    INSERT INTO {EMPLOYEES_TABLE}
    (employee_id, full_name, position, service_line, location, region, skills,
     seniority_level, employee_type, billing_rate, cost_rate, is_available,
     bench_start_date, utilization_current, career_advisor)
    VALUES (
        {eid}, '{name_esc}', '{pos_esc}', '{svc}', '{loc}', '{region}',
        array({', '.join(f"'{s.strip()}'" for s in skills.strip("[]").replace("'","").split(","))}),
        '{seniority}', '{emp_type}', {billing}, {cost}, {avail},
        {f"'{bench}'" if bench else 'NULL'}, {util}, '{advisor_esc}'
    )
    """
    spark.sql(sql)

print(f"Inserted {len(mock_employees)} employees into {EMPLOYEES_TABLE}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 3: Delete existing staffing for projects 1, 2, 3

# COMMAND ----------

spark.sql(f"DELETE FROM {STAFFING_TABLE} WHERE project_id IN (1, 2, 3)")
print("Deleted existing staffing for projects 1, 2, 3")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 4: Insert mock staffing data
# MAGIC Matches MOCK_STAFFING exactly: names, roles, seniority, rates, margins, hours, flagged status.

# COMMAND ----------

# (staffing_id, project_id, employee_id, employee_name, role_on_project, seniority_level, hours_per_week, billing_rate, cost_rate, staffing_margin, start_date, end_date, is_active, employee_type)
mock_staffing = [
    # P001 - Apex Digital Transformation (8 staff, margin target 35%, actual ~18.6%)
    (1001, 1, 1001, "James Richardson", "Lead Architect", "Principal", 40, 210, 380, 12.0, "2025-12-21", "2026-05-10", True, "FTE"),
    (1002, 1, 1002, "Karen Liu", "Technical Lead", "Senior Manager", 40, 175, 315, 18.0, "2025-12-21", "2026-05-10", True, "FTE"),
    (1003, 1, 1003, "Robert Chen", "Senior Developer", "Senior Manager", 40, 175, 290, 15.0, "2025-12-21", "2026-05-10", True, "FTE"),
    (1004, 1, 1004, "Anita Patel", "Developer", "Consultant", 40, 175, 82, 42.0, "2025-12-21", "2026-05-10", True, "FTE"),
    (1005, 1, 1005, "David Okafor", "Data Engineer", "Consultant", 40, 175, 78, 44.0, "2025-12-21", "2026-05-10", True, "FTE"),
    (1006, 1, 1006, "Maya Santos", "Analyst", "Senior Consultant", 40, 175, 105, 34.0, "2025-12-21", "2026-05-10", True, "FTE"),
    (1007, 1, 1007, "Tom Eriksson", "QA Lead", "Senior Consultant", 30, 175, 110, 32.0, "2025-12-21", "2026-05-10", True, "FTE"),
    (1008, 1, 1008, "Lisa Park", "Project Coordinator", "Associate", 20, 175, 55, 58.0, "2025-12-21", "2026-05-10", True, "FTE"),

    # P002 - Meridian Cloud Migration (6 staff, margin target 35%, actual ~22.9%)
    (1009, 2, 1009, "William Foster", "Cloud Architect", "Principal", 40, 167, 400, 8.0, "2025-11-16", "2026-05-03", True, "FTE"),
    (1010, 2, 1010, "Elena Vasquez", "Migration Lead", "Senior Manager", 40, 167, 310, 14.0, "2025-11-16", "2026-05-03", True, "FTE"),
    (1011, 2, 1011, "Priya Kapoor", "Cloud Engineer", "Consultant", 40, 167, 85, 38.0, "2025-11-16", "2026-05-03", True, "FTE"),
    (1012, 2, 1012, "Marcus Chen", "DevOps Engineer", "Consultant", 40, 167, 78, 41.0, "2025-11-16", "2026-05-03", True, "FTE"),
    (1013, 2, 1013, "Aisha Khan", "Analyst", "Senior Consultant", 40, 167, 108, 28.0, "2025-11-16", "2026-05-03", True, "FTE"),
    (1014, 2, 1014, "Noah Williams", "Jr. Developer", "Associate", 30, 167, 52, 62.0, "2025-11-16", "2026-05-03", True, "FTE"),

    # P003 - NovaCorp Data Platform (10 staff, margin target 35%, actual ~20%)
    (1015, 3, 1015, "Rachel Foster", "Data Architect", "Principal", 30, 131, 360, 6.0, "2025-12-21", "2026-05-31", True, "FTE"),
    (1016, 3, 1016, "Jordan Blake", "Platform Lead", "Senior Manager", 40, 131, 300, 11.0, "2025-12-21", "2026-05-31", True, "FTE"),
    (1017, 3, 1017, "Sarah Chen", "Data Engineer", "Senior Consultant", 40, 131, 105, 34.0, "2025-12-21", "2026-05-31", True, "FTE"),
    (1018, 3, 1018, "James Kowalski", "Data Engineer", "Senior Consultant", 40, 131, 110, 32.0, "2025-12-21", "2026-05-31", True, "FTE"),
    (1019, 3, 1019, "Wei Liu", "ML Engineer", "Consultant", 40, 131, 82, 46.0, "2025-12-21", "2026-05-31", True, "FTE"),
    (1020, 3, 1020, "Sophie Dubois", "Analytics", "Consultant", 40, 131, 78, 48.0, "2025-12-21", "2026-05-31", True, "FTE"),
    (1021, 3, 1021, "Kevin Okafor", "Developer", "Consultant", 40, 131, 80, 47.0, "2025-12-21", "2026-05-31", True, "FTE"),
    (1022, 3, 1022, "Yuki Tanaka", "QA Engineer", "Consultant", 30, 131, 75, 49.0, "2025-12-21", "2026-05-31", True, "FTE"),
    (1023, 3, 1023, "Emma Richardson", "BA", "Associate", 30, 131, 55, 58.0, "2025-12-21", "2026-05-31", True, "FTE"),
    (1024, 3, 1024, "Aiden O'Brien", "DevOps", "Consultant", 40, 131, 78, 48.0, "2025-12-21", "2026-05-31", True, "FTE"),
]

for s in mock_staffing:
    sid, pid, eid, name, role, seniority, hours, billing, cost, margin, start, end, active, etype = s
    name_esc = name.replace("'", "''")
    role_esc = role.replace("'", "''")
    sql = f"""
    INSERT INTO {STAFFING_TABLE}
    (staffing_id, project_id, employee_id, employee_name, role_on_project, seniority_level,
     hours_per_week, billing_rate, cost_rate, staffing_margin, start_date, end_date, is_active, employee_type)
    VALUES (
        {sid}, {pid}, {eid}, '{name_esc}', '{role_esc}', '{seniority}',
        {hours}, {billing}, {cost}, {margin}, '{start}', '{end}', {active}, '{etype}'
    )
    """
    spark.sql(sql)

print(f"Inserted {len(mock_staffing)} staffing records into {STAFFING_TABLE}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 5: Verify

# COMMAND ----------

for pid in [1, 2, 3]:
    df = spark.sql(f"""
        SELECT employee_name, role_on_project, seniority_level, staffing_margin, hours_per_week, cost_rate, billing_rate
        FROM {STAFFING_TABLE}
        WHERE project_id = {pid} AND is_active = TRUE
        ORDER BY staffing_margin ASC
    """)
    print(f"\n=== Project {pid} ({df.count()} staff) ===")
    display(df)

# COMMAND ----------

# Verify senior mix for projects 1-3
spark.sql(f"""
SELECT p.project_id, p.project_name, p.actual_margin, p.margin_target,
    COUNT(*) as total_staff,
    SUM(CASE WHEN ps.seniority_level IN ('Principal', 'Senior Manager') THEN 1 ELSE 0 END) as senior_count,
    ROUND(SUM(CASE WHEN ps.seniority_level IN ('Principal', 'Senior Manager') THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 0) as senior_mix_pct
FROM {CATALOG}.{SCHEMA}.projects_cfo p
JOIN {STAFFING_TABLE} ps ON p.project_id = ps.project_id
WHERE p.project_id IN (1, 2, 3) AND ps.is_active = TRUE
GROUP BY p.project_id, p.project_name, p.actual_margin, p.margin_target
ORDER BY p.project_id
""").display()
