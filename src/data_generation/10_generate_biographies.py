# Databricks notebook source
# MAGIC %md
# MAGIC # 10 - Generate Rich Employee Biographies via LLM
# MAGIC
# MAGIC Uses the Opus 4.6 Model Serving endpoint to generate realistic, detailed biographies
# MAGIC for **all 134 employees** (96 original + 38 RCC). Each biography (400-600 words) includes:
# MAGIC - Professional background with specific certifications and years of experience
# MAGIC - 2-4 previous project descriptions with dollar values, durations, and measurable outcomes
# MAGIC - References to colleagues they've worked with (from the same employee list)
# MAGIC - Performance rating summaries
# MAGIC - Deep domain expertise and consulting approach
# MAGIC
# MAGIC Biographies are designed to provide rich semantic signals for agent-based matching —
# MAGIC an agent reading a biography should be able to generate detailed justifications for
# MAGIC why this person is a good fit for a specific project, citing specific certifications,
# MAGIC project outcomes, and team collaboration history.
# MAGIC
# MAGIC **Tables modified:**
# MAGIC - `employees_cfo` — ADD `biography` column, UPDATE all 134 rows
# MAGIC - `employees` — UPDATE `biography` column for all 134 rows (after notebook 09 runs)
# MAGIC
# MAGIC **Endpoint:** `bb-cfo-opus-46` via AI Gateway
# MAGIC
# MAGIC **Run time:** ~25-40 minutes for 134 employees (sequential calls with rate limiting)

# COMMAND ----------

# MAGIC %pip install openai
# MAGIC dbutils.library.restartPython()

# COMMAND ----------

import os
import time
import json
import logging
from openai import OpenAI

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("bio_generator")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Configuration

# COMMAND ----------

dbutils.widgets.text("catalog", "financial_services")
dbutils.widgets.text("schema", "billable_brilliance")
CATALOG = dbutils.widgets.get("catalog")
SCHEMA = dbutils.widgets.get("schema")
EMPLOYEES_CFO = f"{CATALOG}.{SCHEMA}.employees_cfo"
EMPLOYEES_BASE = f"{CATALOG}.{SCHEMA}.employees"

# AI Gateway endpoint
dbutils.widgets.text("llm_base_url", "")
dbutils.widgets.text("llm_model", "databricks-claude-sonnet-4-6")
ENDPOINT_BASE_URL = dbutils.widgets.get("llm_base_url") or f"https://{spark.conf.get('spark.databricks.workspaceUrl')}/serving-endpoints"
MODEL_NAME = dbutils.widgets.get("llm_model")

# Rate limiting: pause between API calls to be respectful
DELAY_BETWEEN_CALLS = 1.0  # seconds

# Get token from notebook context
DATABRICKS_TOKEN = dbutils.notebook.entry_point.getDbutils().notebook().getContext().apiToken().get()

client = OpenAI(
    api_key=DATABRICKS_TOKEN,
    base_url=ENDPOINT_BASE_URL
)

print(f"Endpoint: {ENDPOINT_BASE_URL}")
print(f"Model: {MODEL_NAME}")
print("Client initialized successfully")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 1: Add `biography` column to `employees_cfo` if it doesn't exist

# COMMAND ----------

spark.sql(f"ALTER TABLE {EMPLOYEES_CFO} ADD COLUMNS (biography STRING COMMENT 'LLM-generated professional biography with project history and domain expertise')")
print(f"Added biography column to {EMPLOYEES_CFO}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 2: Load all employees

# COMMAND ----------

employees_df = spark.sql(f"""
SELECT
    employee_id,
    full_name,
    position,
    seniority_level,
    service_line,
    location,
    region,
    skills,
    employee_type
FROM {EMPLOYEES_CFO}
ORDER BY employee_id
""")

employees = employees_df.collect()
print(f"Loaded {len(employees)} employees for biography generation")

# Build colleague lookup: for each employee, find 3-5 colleagues in the same service line
# These names will be passed to the LLM so it can reference real coworkers in project descriptions
import random
random.seed(42)  # Reproducible colleague assignments

service_line_map = {}
for emp in employees:
    sl = emp.service_line
    if sl not in service_line_map:
        service_line_map[sl] = []
    service_line_map[sl].append(emp.full_name)

def get_colleagues(emp, max_colleagues=5):
    """Get 3-5 random colleague names from the same service line, excluding self."""
    pool = [name for name in service_line_map.get(emp.service_line, []) if name != emp.full_name]
    if not pool:
        # Fall back to any other employees
        pool = [e.full_name for e in employees if e.full_name != emp.full_name]
    return random.sample(pool, min(max_colleagues, len(pool)))

print(f"Service lines: {list(service_line_map.keys())}")
print(f"Example colleagues for {employees[0].full_name}: {get_colleagues(employees[0])}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 3: Define the biography generation prompt

# COMMAND ----------

SYSTEM_PROMPT = """You are writing realistic professional biographies for consultants at a large professional services firm specializing in technology, data, cloud, cybersecurity, and advisory services. The firm serves enterprise clients across financial services, healthcare, retail, energy, and technology industries.

Each biography should read like an internal talent profile that a staffing manager or AI agent would use to evaluate fit for a project. An agent reading this biography should be able to cite specific certifications, project outcomes, and colleague relationships when justifying why this person is a good match for a new engagement. Write in third person.

Structure the biography as follows:

1. **Opening paragraph (3-4 sentences):** Career summary including specific years of experience (infer from seniority: Principal=15-20yr, Senior Manager=12-16yr, Manager=8-12yr, Senior Consultant=5-8yr, Consultant=3-5yr, Associate=0-3yr). Include years of experience in specific domain areas (e.g., "with 8 years of cloud architecture experience and 5 years focused on financial services migrations"). State 2-4 professional certifications relevant to their skills (e.g., AWS Solutions Architect Professional, Terraform Associate, PMP, Databricks Data Engineer Associate, Azure Solutions Architect Expert, CISSP, etc.). Mention their consulting approach and what they are known for.

2. **Previous project experience (3-4 projects):** Each project should be 3-4 sentences describing:
   - The client industry (do NOT use real company names — use descriptive references like "a Fortune 500 financial services firm" or "a major healthcare provider")
   - The project dollar value ($500K-$5M range, calibrated to seniority — Principals lead $2M-$5M engagements, Consultants contribute to $500K-$2M projects)
   - The project duration in weeks (8-24 weeks)
   - Their specific role, contribution, and team members they collaborated with (use the provided colleague names)
   - A concrete, measurable outcome (e.g., "achieved 98% uptime SLA compliance", "reduced infrastructure costs by 40%", "delivered 3 weeks ahead of schedule and 8% under budget", "increased data processing throughput by 3x", "onboarded 200+ users within first month")
   Projects must directly relate to their listed skills and service line.

3. **Performance and reputation paragraph (2-3 sentences):** Include a performance rating summary (e.g., "consistently rated 4.6/5.0 across engagements over the past three years" — vary the rating between 3.8-4.9 based on seniority, with Principals averaging 4.5+). Mention their reputation among clients and colleagues. Reference specific industries where they have repeat experience.

4. **Domain depth paragraph (2-3 sentences):** What makes them distinctive — specific technical or business depth beyond their certifications, methodologies they specialize in (Agile, SAFe, TOGAF, etc.), and their approach to knowledge transfer or mentorship (especially for senior roles).

Rules:
- Do NOT invent skills they don't have — only reference skills from the provided list
- Do NOT mention billing rates, cost rates, availability, or utilization
- Do NOT use the word "passionate" or "driven" — use specific, concrete language
- Match the depth and gravitas to their seniority level — a Principal's bio should reflect strategic leadership, client relationships, and multi-million dollar engagement oversight; an Associate's should reflect technical aptitude, rapid skill acquisition, and contributions to larger team efforts
- Keep the total biography between 400-600 words
- Use the provided colleague names naturally in project descriptions (e.g., "collaborated with [Name] on the data engineering workstream")
- Performance ratings should feel realistic — not everyone is 4.9/5.0. Associates might be 3.8-4.2, Consultants 4.0-4.5, Senior Consultants 4.2-4.6, Managers 4.3-4.7, Senior Managers 4.4-4.8, Principals 4.5-4.9
- Use professional but natural language — this should sound like a real person's profile, not a template"""

def build_user_prompt(emp, colleagues):
    """Build the per-employee prompt from their structured attributes and colleague names."""
    skills_list = emp.skills if isinstance(emp.skills, list) else [s.strip().strip("'\"") for s in str(emp.skills).strip("[]").split(",")]
    skills_str = ", ".join(skills_list)
    colleagues_str = ", ".join(colleagues) if colleagues else "N/A"

    return f"""Generate a professional biography for this consultant:

- **Name:** {emp.full_name}
- **Position:** {emp.position}
- **Seniority Level:** {emp.seniority_level}
- **Service Line:** {emp.service_line}
- **Location:** {emp.location}
- **Region:** {emp.region}
- **Skills:** {skills_str}
- **Employment Type:** {emp.employee_type}
- **Colleagues in same service line (reference 2-4 of these naturally in project descriptions):** {colleagues_str}

Write their biography now."""

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 4: Test with one employee before running the full batch

# COMMAND ----------

test_emp = employees[0]
test_colleagues = get_colleagues(test_emp)
test_prompt = build_user_prompt(test_emp, test_colleagues)
print(f"Test prompt for {test_emp.full_name}:\n")
print(test_prompt)
print("\n--- Generating ---\n")

test_response = client.chat.completions.create(
    messages=[
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": test_prompt}
    ],
    model=MODEL_NAME,
    max_tokens=2048,
    temperature=0.8  # Some variety but consistent quality
)

test_bio = test_response.choices[0].message.content
word_count = len(test_bio.split())
print(f"Generated biography for {test_emp.full_name} ({len(test_bio)} chars, ~{word_count} words):\n")
print(test_bio)
print(f"\n--- Word count: {word_count} (target: 400-600) ---")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 5: Generate biographies for all employees
# MAGIC
# MAGIC Processes sequentially with checkpointing — if interrupted, re-running will skip
# MAGIC employees that already have biographies.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 5a: Reset old template biographies for the original 96 employees
# MAGIC
# MAGIC The original 96 employees had template bios ("I am a...") which the checkpoint logic
# MAGIC considers as "already generated." This cell NULLs them out so they get regenerated
# MAGIC with the rich LLM prompt. Only resets bios that look like the old template pattern.
# MAGIC **Run this cell to regenerate bios for all 96 originals.**

# COMMAND ----------

reset_count = spark.sql(f"""
    UPDATE {EMPLOYEES_CFO}
    SET biography = NULL
    WHERE employee_id < 1001
      AND (biography IS NULL OR biography LIKE 'I am a %' OR LENGTH(biography) < 400)
""")
display(reset_count)
print("Reset template biographies for original employees — they will be regenerated in Step 5b")

# COMMAND ----------

# Check which employees already have biographies (for resume/checkpoint)
existing_bios = spark.sql(f"""
    SELECT employee_id FROM {EMPLOYEES_CFO} WHERE biography IS NOT NULL AND LENGTH(biography) > 100
""").collect()
existing_ids = {row.employee_id for row in existing_bios}
print(f"Employees with existing rich biographies: {len(existing_ids)}")
print(f"Employees needing generation: {len(employees) - len(existing_ids)}")

# COMMAND ----------

generated_count = 0
error_count = 0
skipped_count = 0

for i, emp in enumerate(employees):
    # Skip if already generated
    if emp.employee_id in existing_ids:
        skipped_count += 1
        continue

    try:
        colleagues = get_colleagues(emp)
        user_prompt = build_user_prompt(emp, colleagues)

        response = client.chat.completions.create(
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            model=MODEL_NAME,
            max_tokens=2048,
            temperature=0.8
        )

        bio = response.choices[0].message.content.strip()

        # Escape single quotes for SQL
        bio_escaped = bio.replace("'", "''")

        # Write immediately to table (checkpoint)
        spark.sql(f"""
            UPDATE {EMPLOYEES_CFO}
            SET biography = '{bio_escaped}'
            WHERE employee_id = {emp.employee_id}
        """)

        generated_count += 1
        if generated_count % 10 == 0:
            logger.info(f"Progress: {generated_count} generated, {skipped_count} skipped, {error_count} errors ({i+1}/{len(employees)} total)")

        # Rate limiting
        time.sleep(DELAY_BETWEEN_CALLS)

    except Exception as e:
        error_count += 1
        logger.error(f"Error generating bio for {emp.full_name} (ID {emp.employee_id}): {e}")
        # Continue to next employee — can retry failed ones later
        time.sleep(DELAY_BETWEEN_CALLS * 2)  # Extra delay on error

print(f"\n=== COMPLETE ===")
print(f"Generated: {generated_count}")
print(f"Skipped (already had bio): {skipped_count}")
print(f"Errors: {error_count}")
print(f"Total employees: {len(employees)}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 6: Verify — sample generated biographies

# COMMAND ----------

sample_df = spark.sql(f"""
SELECT employee_id, full_name, seniority_level, service_line, biography
FROM {EMPLOYEES_CFO}
WHERE biography IS NOT NULL
ORDER BY employee_id
LIMIT 5
""")
display(sample_df)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 7: Copy biographies to base `employees` table
# MAGIC
# MAGIC Updates the `biography` column in the base `employees` table for ALL 134 employees
# MAGIC (96 original + 38 RCC). This replaces the old template bios ("I am a...") with the
# MAGIC rich LLM-generated bios. Notebook 09 must be run first so all 134 employees exist
# MAGIC in the base table. The base `employees` table feeds the `employees_vsi` Vector
# MAGIC Search Index, so after this MERGE, all employees will have rich bios accessible via VSI.

# COMMAND ----------

update_count = spark.sql(f"""
MERGE INTO {EMPLOYEES_BASE} AS base
USING {EMPLOYEES_CFO} AS cfo
ON base.employee_id = cfo.employee_id
WHEN MATCHED AND cfo.biography IS NOT NULL THEN
    UPDATE SET base.biography = cfo.biography
""")

display(update_count)
print("Biographies synced to base employees table")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 8: Verify base table update

# COMMAND ----------

verify_df = spark.sql(f"""
SELECT
    COUNT(*) as total,
    SUM(CASE WHEN biography IS NOT NULL AND LENGTH(biography) > 100 THEN 1 ELSE 0 END) as has_rich_bio,
    SUM(CASE WHEN biography LIKE 'I am a %' THEN 1 ELSE 0 END) as has_template_bio
FROM {EMPLOYEES_BASE}
""")
display(verify_df)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Retry failed employees (run if Step 5 had errors)

# COMMAND ----------

# failed_df = spark.sql(f"""
#     SELECT employee_id, full_name, position, seniority_level, service_line, location, region, skills, employee_type
#     FROM {EMPLOYEES_CFO}
#     WHERE biography IS NULL OR LENGTH(biography) < 100
#     ORDER BY employee_id
# """)
# failed = failed_df.collect()
# print(f"Employees needing retry: {len(failed)}")
# # Re-run the generation loop above with `employees = failed`
