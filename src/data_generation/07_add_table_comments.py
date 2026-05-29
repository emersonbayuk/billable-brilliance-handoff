# Databricks notebook source
# MAGIC %md
# MAGIC # 07 - Add Table & Column Comments for Genie
# MAGIC
# MAGIC Adds semantic COMMENT metadata to all tables and key columns.
# MAGIC Genie uses these comments to understand what each table/column means
# MAGIC and generate better SQL for natural language questions.
# MAGIC
# MAGIC **Run this after all other notebooks** (01-06) to ensure all tables exist.

# COMMAND ----------

dbutils.widgets.text("catalog", "financial_services")
dbutils.widgets.text("schema", "billable_brilliance")
CATALOG = dbutils.widgets.get("catalog")
SCHEMA = dbutils.widgets.get("schema")

def run_comment(sql):
    """Execute a COMMENT statement and print status."""
    try:
        spark.sql(sql)
        # Extract table/column name for logging
        print(f"  ✓ {sql[:80]}...")
    except Exception as e:
        print(f"  ✗ FAILED: {str(e)[:100]}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Table-Level Comments

# COMMAND ----------

print("Setting table comments...")

table_comments = {
    f"{CATALOG}.{SCHEMA}.employees_cfo": (
        "Master employee roster for the professional services firm. Contains FTEs, contractors, and admin staff "
        "with seniority levels (Partner through Associate), billing and cost rates, current utilization percentage, "
        "bench availability, and skill arrays. Skills vocabulary: AI, SQL, Python, Data Engineering, Excel, "
        "Project Management, Tax SME, Healthcare SME, FINS SME, Audit SME, Accounting SME. "
        "Scarce skills with insufficient internal supply: AI, Tax SME, SQL, Healthcare SME. "
        "Seniority hierarchy from highest to lowest: Partner, Principal, Senior Manager, Manager, "
        "Senior Consultant, Consultant, Associate. Higher seniority means higher billing and cost rates."
    ),
    f"{CATALOG}.{SCHEMA}.projects_cfo": (
        "Active and completed client engagements with contract values, margin targets vs actuals, "
        "partner assignments, and required skills. The firm standard margin_target is 35 percent. "
        "When actual_margin is significantly below margin_target, the project has a staffing mix problem, "
        "typically too many senior resources (Principals, Senior Managers) on a fixed-price contract whose "
        "price was set assuming a balanced seniority mix. Required_skills uses the same vocabulary as "
        "employees_cfo.skills, enabling joins to find which projects need scarce skills."
    ),
    f"{CATALOG}.{SCHEMA}.project_staffing_cfo": (
        "Employee-to-project staffing assignments with per-seat margin data. "
        "Staffing_margin equals (billing_rate minus cost_rate) divided by billing_rate times 100. "
        "On fixed-price contracts, billing_rate is constrained by contract value divided by "
        "(headcount times weeks times 40 hours). When senior resources are assigned, their high "
        "cost_rate produces low staffing_margin. Employee_type distinguishes FTE from Contractor "
        "assignments. Contractors fill skill gaps at 30 to 50 percent cost premium over equivalent FTEs."
    ),
    f"{CATALOG}.{SCHEMA}.rfp_extract_structured_cfo": (
        "Pipeline of incoming RFP (Request for Proposal) opportunities with status tracking. "
        "Rfp_status lifecycle: New, In Review, Proposal Sent, Won, Lost, Expired. "
        "Stale RFPs with status New for 20 or more days represent revenue at risk from unactioned pipeline. "
        "Estimated_deal_value quantifies the dollar value of pipeline opportunities. "
        "Assigned_partner links pipeline ownership to the same partners who manage active projects."
    ),
    f"{CATALOG}.{SCHEMA}.monthly_metrics_cfo": (
        "Monthly aggregated workforce metrics by seniority level and region. "
        "Contains 6 months of historical data and 6 months of forecast (is_forecast equals true). "
        "Utilization_rate equals billable_hours divided by available_hours times 100. "
        "Contractor_cost and fte_cost show the outsourcing mix. Rising contractor_cost indicates "
        "internal skill gaps being filled at premium rates. Budgeted_headcount versus total_headcount "
        "shows the hiring gap where demand outpaces the ability to recruit."
    ),
    f"{CATALOG}.{SCHEMA}.sold_projects_monthly_cfo": (
        "Monthly total sold contract value in dollars and unfilled open headcount across sold projects. "
        "Growing open_headcount alongside growing sold_contract_value means the firm is winning work "
        "it cannot fully staff, representing unrealized revenue and money left on the table. "
        "Is_forecast distinguishes historical from projected months."
    ),
    f"{CATALOG}.{SCHEMA}.skill_demand_supply_cfo": (
        "Monthly skill-level demand versus internal FTE supply analysis. This is the key bridge table "
        "that explains WHY contractor costs are rising. Positive gap_headcount means demand exceeds "
        "supply for that skill. Contractor_fills shows how many contractors are engaged to cover the gap. "
        "Critical skill gaps in AI, Tax SME, SQL, and Healthcare SME are the root cause of rising "
        "contractor costs. The firm lacks internal talent in these areas so must outsource at "
        "30 to 50 percent cost premium. When asked about contractor costs or outsourcing trends, "
        "this table provides the root cause analysis by skill."
    ),
}

for table, comment in table_comments.items():
    run_comment(f"COMMENT ON TABLE {table} IS '{comment}'")

print(f"\nSet {len(table_comments)} table comments.")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Column-Level Comments — employees_cfo

# COMMAND ----------

print("Setting column comments for employees_cfo...")

emp_table = f"{CATALOG}.{SCHEMA}.employees_cfo"
emp_comments = {
    "employee_id": "Unique identifier for the employee",
    "full_name": "Employee full name",
    "position": "Job title or position name",
    "service_line": "Business service line the employee belongs to",
    "location": "Office location",
    "region": "Geographic region: AMER, EMEA, APAC, or LATAM",
    "skills": "Array of skill tags from the standard vocabulary. Scarce skills with low internal supply: AI, Tax SME, SQL, Healthcare SME. Abundant skills: Python, Data Engineering, Excel, Project Management, FINS SME, Audit SME, Accounting SME",
    "seniority_level": "Partner, Principal, Senior Manager, Manager, Senior Consultant, Consultant, or Associate. Higher seniority equals higher billing and cost rates but lower expected utilization",
    "employee_type": "FTE (full-time employee), Contractor, or Admin. Contractors cost 30 to 50 percent more than equivalent FTEs for the same work",
    "billing_rate": "Hourly rate charged to clients in dollars. Partners 450 to 600, Associates 100 to 140",
    "cost_rate": "Hourly internal cost including salary and overhead in dollars. Used with billing_rate to calculate staffing margin",
    "is_available": "True if employee is on the bench and not currently staffed to any project. Available for new assignments",
    "bench_start_date": "Date the employee became available on the bench. Used to calculate days since last staffing",
    "utilization_current": "Current month utilization percentage. Equals billable hours divided by available hours times 100",
    "career_advisor": "Name of the employees career advisor or mentor. Notified when staffing changes are proposed",
}

for col, comment in emp_comments.items():
    run_comment(f"ALTER TABLE {emp_table} ALTER COLUMN {col} COMMENT '{comment}'")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Column-Level Comments — projects_cfo

# COMMAND ----------

print("Setting column comments for projects_cfo...")

proj_table = f"{CATALOG}.{SCHEMA}.projects_cfo"
proj_comments = {
    "project_id": "Unique identifier for the project",
    "project_name": "Display name of the project engagement",
    "client_name": "Client organization name",
    "partner_name": "Senior partner responsible for the project. Key for filtering by partner",
    "region": "Geographic region: AMER, EMEA, APAC, or LATAM",
    "office": "Specific office location such as New York, Chicago, London",
    "industry": "Industry vertical of the client",
    "practice_area": "Consulting practice area such as Strategy, Technology, Tax, Audit",
    "status": "Project status: Active, Complete, or On Hold",
    "contract_value": "Total contract value in dollars",
    "margin_target": "Target gross margin percentage. Firm standard is 35 percent",
    "actual_margin": "Current actual gross margin percentage. When far below margin_target it signals senior-heavy staffing mix problem",
    "required_skills": "Array of skills needed for this project. Uses the same vocabulary as employees_cfo.skills. Projects requiring scarce skills like AI, Tax SME, SQL, Healthcare SME often need contractor fills",
    "staffed_headcount": "Number of people currently staffed on the project",
}

for col, comment in proj_comments.items():
    run_comment(f"ALTER TABLE {proj_table} ALTER COLUMN {col} COMMENT '{comment}'")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Column-Level Comments — project_staffing_cfo

# COMMAND ----------

print("Setting column comments for project_staffing_cfo...")

staff_table = f"{CATALOG}.{SCHEMA}.project_staffing_cfo"
staff_comments = {
    "staffing_id": "Unique identifier for this staffing assignment",
    "project_id": "Foreign key to projects_cfo.project_id",
    "employee_id": "Foreign key to employees_cfo.employee_id",
    "employee_name": "Employee full name denormalized for easy display",
    "role_on_project": "The role this employee plays on this project such as Lead Architect or Data Engineer",
    "seniority_level": "Seniority level denormalized from employees_cfo for aggregation",
    "hours_per_week": "Hours per week allocated to this project",
    "billing_rate": "Effective billing rate for this seat on this project in dollars per hour. On fixed-price contracts this is constrained by contract value",
    "cost_rate": "Internal cost rate for this employee in dollars per hour",
    "staffing_margin": "Per-seat margin percentage. Equals (billing_rate minus cost_rate) divided by billing_rate times 100. Low margins on senior resources indicate the staffing mix problem",
    "is_active": "Whether this assignment is currently active",
    "employee_type": "FTE or Contractor. Contractor assignments typically fill skill gaps where internal FTE supply is insufficient at 30 to 50 percent cost premium",
}

for col, comment in staff_comments.items():
    run_comment(f"ALTER TABLE {staff_table} ALTER COLUMN {col} COMMENT '{comment}'")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Column-Level Comments — skill_demand_supply_cfo

# COMMAND ----------

print("Setting column comments for skill_demand_supply_cfo...")

sds_table = f"{CATALOG}.{SCHEMA}.skill_demand_supply_cfo"
sds_comments = {
    "month": "First day of the month. 6 months historical plus 6 months forecast",
    "skill": "Skill name from the standard vocabulary matching employees_cfo.skills and projects_cfo.required_skills",
    "skill_type": "Business or Technical categorization of the skill",
    "demand_headcount": "Number of positions across active and pipeline projects that require this skill this month",
    "supply_headcount": "Number of internal FTE employees who have this skill and are available or assignable",
    "gap_headcount": "Demand minus supply. Positive values mean more demand than internal supply. Large positive gaps in AI, Tax SME, SQL, Healthcare SME are the root cause of increasing contractor costs",
    "contractor_fills": "Number of contractor positions filling this skill gap. Each contractor costs 30 to 50 percent more than an equivalent FTE",
    "contractor_cost": "Total dollar cost of contractor fills for this skill this month",
    "gap_severity": "Critical if gap exceeds 5, Moderate if gap is 2 to 5, Adequate if gap is 1 or less. Critical gaps require strategic hiring or upskilling initiatives",
    "is_forecast": "False for historical months, true for projected future months",
}

for col, comment in sds_comments.items():
    run_comment(f"ALTER TABLE {sds_table} ALTER COLUMN {col} COMMENT '{comment}'")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Column-Level Comments — monthly_metrics_cfo

# COMMAND ----------

print("Setting column comments for monthly_metrics_cfo...")

mm_table = f"{CATALOG}.{SCHEMA}.monthly_metrics_cfo"
mm_comments = {
    "month": "First day of the month. 6 months historical plus 6 months forecast",
    "seniority_level": "Partner through Associate. Each seniority level has different utilization expectations and cost rates",
    "region": "Geographic region: AMER, EMEA, APAC, or LATAM",
    "total_headcount": "Actual headcount at this seniority and region for the month",
    "budgeted_headcount": "Budgeted target headcount. When budgeted exceeds actual the firm is understaffed",
    "utilization_rate": "Percentage of available hours that are billable. Equals billable_hours divided by available_hours times 100",
    "contractor_cost": "Portion of total cost from contractor labor. Rising contractor cost indicates internal skill gaps being filled externally",
    "fte_cost": "Portion of total cost from full-time employee labor",
    "is_forecast": "False for historical data, true for projected future months",
}

for col, comment in mm_comments.items():
    run_comment(f"ALTER TABLE {mm_table} ALTER COLUMN {col} COMMENT '{comment}'")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Column-Level Comments — sold_projects_monthly_cfo

# COMMAND ----------

print("Setting column comments for sold_projects_monthly_cfo...")

sp_table = f"{CATALOG}.{SCHEMA}.sold_projects_monthly_cfo"
sp_comments = {
    "month": "First day of the month",
    "sold_contract_value": "Total dollar value of projects sold or won in this month",
    "open_headcount": "Total unfilled positions across sold projects. Growing open headcount means the firm is winning work it cannot staff",
    "is_forecast": "False for historical data, true for projected future months",
}

for col, comment in sp_comments.items():
    run_comment(f"ALTER TABLE {sp_table} ALTER COLUMN {col} COMMENT '{comment}'")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Column-Level Comments — rfp_extract_structured_cfo

# COMMAND ----------

print("Setting column comments for rfp_extract_structured_cfo...")

rfp_table = f"{CATALOG}.{SCHEMA}.rfp_extract_structured_cfo"
rfp_comments = {
    "rfp_status": "Pipeline status: New, In Review, Proposal Sent, Won, Lost, or Expired. New RFPs older than 20 days are stale pipeline representing revenue at risk",
    "received_date": "Date the RFP was received. Used to calculate days since received for urgency tracking",
    "estimated_deal_value": "Projected contract revenue in dollars if the RFP is won. Quantifies pipeline value at risk from stale opportunities",
    "assigned_partner": "Partner responsible for this RFP. Same partners who manage active projects in projects_cfo",
    "total_positions_required": "Total headcount positions the RFP needs if won",
    "contractor_positions_required": "Subset of positions expected to be filled by contractors",
    "project_duration_weeks": "Expected project duration in weeks",
}

for col, comment in rfp_comments.items():
    run_comment(f"ALTER TABLE {rfp_table} ALTER COLUMN {col} COMMENT '{comment}'")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Verify: Check comments are set

# COMMAND ----------

# Show table comments
tables = [
    "employees_cfo", "projects_cfo", "project_staffing_cfo",
    "rfp_extract_structured_cfo", "monthly_metrics_cfo",
    "sold_projects_monthly_cfo", "skill_demand_supply_cfo"
]

for t in tables:
    result = spark.sql(f"DESCRIBE TABLE EXTENDED {CATALOG}.{SCHEMA}.{t}").filter("col_name = 'Comment'").collect()
    if result:
        print(f"\n{t}:")
        print(f"  {result[0]['data_type'][:120]}...")
    else:
        print(f"\n{t}: (no comment found)")

# COMMAND ----------

# Show column comments for skill_demand_supply_cfo
display(spark.sql(f"DESCRIBE {CATALOG}.{SCHEMA}.skill_demand_supply_cfo"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Done
# MAGIC
# MAGIC All 7 tables now have semantic table-level and column-level COMMENT metadata.
# MAGIC
# MAGIC **Genie can now**:
# MAGIC - Understand what each table and column means from the comments
# MAGIC - Know that scarce skills (AI, Tax SME, SQL, Healthcare SME) drive contractor costs
# MAGIC - Know the firm's 35% margin target
# MAGIC - Trace from contractor costs → skill gaps → specific projects
# MAGIC
# MAGIC **Next steps**:
# MAGIC 1. Register all 7 tables in Genie Space
# MAGIC 2. Add Genie Space instructions
# MAGIC 3. Test question chains