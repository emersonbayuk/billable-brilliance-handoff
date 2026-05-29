# Databricks notebook source
# MAGIC %md
# MAGIC # 11 - Create Documents Volume, Table, and Generate RFP Documents
# MAGIC
# MAGIC Sets up the unstructured data infrastructure for agent-based retrieval:
# MAGIC 1. Creates a Unity Catalog **Volume** (`documents`) for storing files
# MAGIC 2. Creates a **`documents_cfo`** table for indexing document content
# MAGIC 3. Generates full RFP documents (2-4 pages each) via the Opus 4.6 endpoint
# MAGIC 4. Stores documents in both Volume (as text files) and table (for VSI indexing)
# MAGIC
# MAGIC **After this notebook runs**, create `documents_vsi` Vector Search Index over
# MAGIC `documents_cfo.content` to enable semantic search.
# MAGIC
# MAGIC **Endpoint:** `bb-cfo-opus-46` via AI Gateway
# MAGIC
# MAGIC **Run time:** ~10-20 minutes depending on number of RFPs

# COMMAND ----------

# MAGIC %pip install openai
# MAGIC dbutils.library.restartPython()

# COMMAND ----------

import os
import time
import json
import logging
from openai import OpenAI
from datetime import date

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("doc_generator")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Configuration

# COMMAND ----------

dbutils.widgets.text("catalog", "financial_services")
dbutils.widgets.text("schema", "billable_brilliance")
CATALOG = dbutils.widgets.get("catalog")
SCHEMA = dbutils.widgets.get("schema")
RFP_TABLE = f"{CATALOG}.{SCHEMA}.rfp_extract_structured_cfo"
DOCUMENTS_TABLE = f"{CATALOG}.{SCHEMA}.documents_cfo"
VOLUME_PATH = f"/Volumes/{CATALOG}/{SCHEMA}/documents"

# AI Gateway endpoint
dbutils.widgets.text("llm_base_url", "")
dbutils.widgets.text("llm_model", "databricks-claude-sonnet-4-6")
ENDPOINT_BASE_URL = dbutils.widgets.get("llm_base_url") or f"https://{spark.conf.get('spark.databricks.workspaceUrl')}/serving-endpoints"
MODEL_NAME = dbutils.widgets.get("llm_model")

# Rate limiting
DELAY_BETWEEN_CALLS = 1.5  # seconds

# Get token from notebook context
DATABRICKS_TOKEN = dbutils.notebook.entry_point.getDbutils().notebook().getContext().apiToken().get()

client = OpenAI(
    api_key=DATABRICKS_TOKEN,
    base_url=ENDPOINT_BASE_URL
)

print(f"Endpoint: {ENDPOINT_BASE_URL}")
print(f"Model: {MODEL_NAME}")
print(f"Volume path: {VOLUME_PATH}")
print("Client initialized successfully")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 1: Create Volume

# COMMAND ----------

spark.sql(f"""
CREATE VOLUME IF NOT EXISTS {CATALOG}.{SCHEMA}.documents
COMMENT 'Unstructured documents for RAG and agent retrieval — RFPs, SOWs, project histories'
""")
print(f"Volume created: {VOLUME_PATH}")

# Create subdirectories
dbutils.fs.mkdirs(f"{VOLUME_PATH}/rfps")
dbutils.fs.mkdirs(f"{VOLUME_PATH}/sows")
dbutils.fs.mkdirs(f"{VOLUME_PATH}/project_histories")
print("Subdirectories created: rfps/, sows/, project_histories/")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 2: Create `documents_cfo` table

# COMMAND ----------

spark.sql(f"""
CREATE TABLE IF NOT EXISTS {DOCUMENTS_TABLE} (
    document_id INT COMMENT 'Unique document identifier',
    document_type STRING COMMENT 'Type: rfp, sow, project_history',
    reference_id STRING COMMENT 'Foreign key reference, e.g. RFP001, P001',
    title STRING COMMENT 'Document title',
    content STRING COMMENT 'Full document text for VSI indexing and agent retrieval',
    file_path STRING COMMENT 'Volume path to the stored file',
    created_date DATE COMMENT 'Date document was generated'
)
COMMENT 'Unstructured document content for Vector Search indexing and agent RAG'
""")
print(f"Table created: {DOCUMENTS_TABLE}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 3: Load RFPs to generate documents for

# COMMAND ----------

PROJECTS_TABLE = f"{CATALOG}.{SCHEMA}.projects_cfo"

# Load ALL RFPs (all statuses) — we want documents for the full corpus
rfps_df = spark.sql(f"""
SELECT
    RFP_ID,
    project_title,
    client_name,
    primary_industry,
    estimated_deal_value,
    rfp_status,
    total_positions_required,
    contractor_positions_required,
    project_duration_weeks,
    required_skills,
    project_region
FROM {RFP_TABLE}
ORDER BY RFP_ID
""")

rfps = rfps_df.collect()
print(f"Loaded {len(rfps)} RFPs (all statuses) for document generation")

# Load sold projects (P001, P002, P003, etc.) — these need project description/SOW documents too
projects_df = spark.sql(f"""
SELECT
    project_id,
    project_name,
    client_name,
    region,
    office,
    contract_value,
    margin_target,
    staffed_headcount,
    status,
    start_date,
    end_date,
    required_skills
FROM {PROJECTS_TABLE}
WHERE status = 'Active'
ORDER BY project_id
""")

projects = projects_df.collect()
print(f"Loaded {len(projects)} active sold projects for document generation")

# Check which documents already exist (for checkpointing)
# NOTE: If you want to regenerate ALL documents (e.g., after a schema or prompt change),
# uncomment the DELETE below to clear existing docs first.
# spark.sql(f"DELETE FROM {DOCUMENTS_TABLE}")
# print("Cleared existing documents for full regeneration")

existing_docs = spark.sql(f"""
    SELECT reference_id FROM {DOCUMENTS_TABLE}
""").collect()
existing_doc_ids = {row.reference_id for row in existing_docs}
print(f"Existing documents: {len(existing_doc_ids)} (these will be skipped)")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 4: Define the RFP document generation prompt

# COMMAND ----------

RFP_SYSTEM_PROMPT = """You are generating realistic Request for Proposal (RFP) documents for a professional services consulting firm. These RFPs come from enterprise clients seeking technology, data, cloud, and advisory services.

Each RFP should be a comprehensive 800-1200 word document structured as follows:

1. **Executive Summary (100-150 words):** Client overview (use the provided client name and industry), business challenge driving this RFP, strategic objectives, and desired outcomes. Be specific about why they need outside consulting help.

2. **Scope of Work (150-200 words):** Detailed description of the project scope, key workstreams (3-5), deliverables expected, and any technology platforms or tools specified. Reference the required skills naturally.

3. **Timeline and Milestones (100-150 words):** Project phases with week ranges, key milestone dates, go-live expectations. Use the provided duration.

4. **Technical Requirements (150-200 words):** Specific technical capabilities needed, platform requirements, integration points, data requirements, security and compliance standards. Must align with the required skills list.

5. **Team Requirements (100-150 words):** Number of resources needed (use provided headcount), seniority mix expectations, required certifications, onsite vs remote expectations, contractor allowance.

6. **Evaluation Criteria (80-120 words):** How proposals will be scored — typically: technical approach (30%), team qualifications (25%), relevant experience (25%), commercial terms (20%). Include any mandatory requirements.

7. **Commercial Terms (80-120 words):** Budget range indication, payment structure expectations (T&M vs fixed), invoicing cadence, travel and expense policies.

8. **Submission Instructions (50-80 words):** Response deadline, format requirements, point of contact, Q&A process.

Rules:
- Use the provided client name and industry — do NOT change them
- Reference the provided skills naturally throughout the document
- Make dollar amounts and headcount consistent with the provided values
- Write in formal RFP language — this should read like a real client document
- Include specific technical details that demonstrate domain knowledge
- Do NOT use generic filler — every sentence should contain actionable information"""

def build_rfp_prompt(rfp):
    """Build the per-RFP prompt from structured attributes."""
    skills = rfp.required_skills if rfp.required_skills else "General consulting"
    deal_value = rfp.estimated_deal_value if rfp.estimated_deal_value else 1500000
    duration = rfp.project_duration_weeks if rfp.project_duration_weeks else 16
    total_positions = rfp.total_positions_required if rfp.total_positions_required else 8
    contractor_positions = rfp.contractor_positions_required if rfp.contractor_positions_required else 2

    return f"""Generate a complete RFP document for the following engagement:

- **Project Title:** {rfp.project_title}
- **Client Name:** {rfp.client_name}
- **Industry:** {rfp.primary_industry}
- **Estimated Deal Value:** ${deal_value:,.0f}
- **Project Duration:** {duration} weeks
- **Total Positions Required:** {total_positions} (including {contractor_positions} contractor positions)
- **Required Skills:** {skills}
- **Region:** {rfp.project_region or 'AMER'}

Generate the full RFP document now."""

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 5: Test with one RFP

# COMMAND ----------

if rfps:
    test_rfp = rfps[0]
    test_prompt = build_rfp_prompt(test_rfp)
    print(f"Test prompt for RFP {test_rfp.RFP_ID} ({test_rfp.project_title}):\n")
    print(test_prompt)
    print("\n--- Generating ---\n")

    test_response = client.chat.completions.create(
        messages=[
            {"role": "system", "content": RFP_SYSTEM_PROMPT},
            {"role": "user", "content": test_prompt}
        ],
        model=MODEL_NAME,
        max_tokens=4096,
        temperature=0.7
    )

    test_doc = test_response.choices[0].message.content
    word_count = len(test_doc.split())
    print(f"Generated RFP document ({len(test_doc)} chars, ~{word_count} words):\n")
    print(test_doc[:2000])
    print(f"\n... (truncated, {word_count} total words, target: 800-1200)")
else:
    print("No RFPs found!")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 6: Generate all RFP documents

# COMMAND ----------

generated_count = 0
error_count = 0
skipped_count = 0
doc_id_counter = 1

# Get next available document_id
max_id_row = spark.sql(f"SELECT COALESCE(MAX(document_id), 0) as max_id FROM {DOCUMENTS_TABLE}").collect()
doc_id_counter = max_id_row[0].max_id + 1

for i, rfp in enumerate(rfps):
    rfp_ref = f"RFP{rfp.RFP_ID:03d}" if isinstance(rfp.RFP_ID, int) else str(rfp.RFP_ID)

    # Skip if already generated
    if rfp_ref in existing_doc_ids:
        skipped_count += 1
        continue

    try:
        user_prompt = build_rfp_prompt(rfp)

        response = client.chat.completions.create(
            messages=[
                {"role": "system", "content": RFP_SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            model=MODEL_NAME,
            max_tokens=4096,
            temperature=0.7
        )

        doc_content = response.choices[0].message.content.strip()
        doc_title = f"RFP: {rfp.project_title}"
        file_name = f"rfp_{rfp_ref.lower()}.txt"
        file_path = f"{VOLUME_PATH}/rfps/{file_name}"

        # Write to Volume
        dbutils.fs.put(file_path, doc_content, overwrite=True)

        # Insert into documents table
        doc_escaped = doc_content.replace("'", "''")
        title_escaped = doc_title.replace("'", "''")

        spark.sql(f"""
            INSERT INTO {DOCUMENTS_TABLE}
            (document_id, document_type, reference_id, title, content, file_path, created_date)
            VALUES (
                {doc_id_counter}, 'rfp', '{rfp_ref}', '{title_escaped}',
                '{doc_escaped}', '{file_path}', CURRENT_DATE()
            )
        """)

        doc_id_counter += 1
        generated_count += 1
        logger.info(f"Generated RFP document for {rfp_ref}: {rfp.project_title} ({len(doc_content)} chars)")

        time.sleep(DELAY_BETWEEN_CALLS)

    except Exception as e:
        error_count += 1
        logger.error(f"Error generating document for {rfp_ref}: {e}")
        time.sleep(DELAY_BETWEEN_CALLS * 2)

print(f"\n=== COMPLETE ===")
print(f"Generated: {generated_count}")
print(f"Skipped (already existed): {skipped_count}")
print(f"Errors: {error_count}")
print(f"Total RFPs processed: {len(rfps)}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 6b: Generate Statement of Work (SOW) documents for sold projects
# MAGIC
# MAGIC The sold projects (P001, P002, P003, etc.) in the RCC need full SOW documents so
# MAGIC agents have project context for swap explanations, and users can preview them
# MAGIC in the UI (similar to how RFPs are previewed in the Pipeline Proposals section).

# COMMAND ----------

SOW_SYSTEM_PROMPT = """You are generating realistic Statement of Work (SOW) documents for active consulting engagements at a large professional services firm specializing in technology, data, cloud, cybersecurity, and advisory services.

Each SOW should be a comprehensive 800-1200 word document structured as follows:

1. **Executive Summary (100-150 words):** Engagement overview — client name, industry, why they engaged the firm, the core business problem being solved, and the expected strategic outcome. This should read like the opening section of a formal SOW that both parties have signed.

2. **Scope of Work (150-200 words):** Detailed description of what is in scope, organized into 3-5 workstreams. Each workstream should have a clear name, description, and expected deliverables. Reference the required skills and technologies naturally. Also state what is explicitly out of scope (2-3 items).

3. **Project Timeline and Milestones (100-150 words):** Phase breakdown with week ranges (e.g., "Phase 1: Discovery & Assessment — Weeks 1-4"). Include 4-6 key milestones with specific deliverables due at each. Reference the total duration.

4. **Team Structure and Staffing Model (100-150 words):** Number of resources by seniority level (Principal, Senior Manager, Senior Consultant, Consultant, Associate). Define key roles (Engagement Lead, Technical Architect, etc.). Specify FTE vs contractor mix. Reference the provided headcount.

5. **Technical Requirements and Architecture (150-200 words):** Platforms, tools, frameworks, and methodologies specified in the SOW. Data requirements, integration points, security and compliance standards. Cloud infrastructure requirements. Must align with the required skills list.

6. **Commercials and Billing Structure (100-150 words):** Total contract value, billing model (T&M, fixed-price, or blended), rate card structure by seniority tier, invoicing cadence (monthly), payment terms (Net 30/45), travel and expense policy. Reference the margin target.

7. **Governance and Escalation (80-120 words):** Steering committee cadence, status reporting frequency, change request process, escalation path, key stakeholders from both client and consulting side.

8. **Acceptance Criteria and Sign-Off (50-80 words):** How deliverables are accepted, review periods, sign-off authority, warranty/support period after go-live.

Rules:
- Use the provided client name and project details — do NOT change them
- Write in formal SOW contract language — this is a signed engagement document
- Reference the provided skills naturally throughout the technical sections
- Make dollar amounts, headcount, and duration consistent with provided values
- Include specific technical details that demonstrate domain knowledge
- Do NOT use generic filler — every sentence should contain actionable, contractual information
- This should feel like a real document that a CFO or VP would review and approve
- The Team Structure section MUST use the exact team roster provided — do not invent team members or roles"""

STAFFING_TABLE = f"{CATALOG}.{SCHEMA}.project_staffing_cfo"

def get_project_team(project_id):
    """Query the actual team staffed on this project from project_staffing_cfo."""
    team_df = spark.sql(f"""
    SELECT
        ps.employee_name,
        ps.role_on_project,
        ps.seniority_level,
        ps.hours_per_week,
        ps.billing_rate,
        ps.cost_rate,
        ps.staffing_margin,
        ps.employee_type
    FROM {STAFFING_TABLE} ps
    WHERE ps.project_id = {project_id} AND ps.is_active = TRUE
    ORDER BY
        CASE ps.seniority_level
            WHEN 'Principal' THEN 1
            WHEN 'Senior Manager' THEN 2
            WHEN 'Manager' THEN 3
            WHEN 'Senior Consultant' THEN 4
            WHEN 'Consultant' THEN 5
            WHEN 'Associate' THEN 6
            ELSE 7
        END
    """)
    return team_df.collect()

def format_team_roster(team_rows):
    """Format team data into a structured string for the SOW prompt."""
    if not team_rows:
        return "No staffing data available"

    lines = []
    seniority_counts = {}
    fte_count = 0
    contractor_count = 0

    for row in team_rows:
        emp_type_label = "FTE" if row.employee_type == "FTE" else "Contractor"
        lines.append(
            f"  - {row.employee_name} | {row.role_on_project} | {row.seniority_level} | "
            f"{row.hours_per_week} hrs/wk | {emp_type_label}"
        )
        seniority_counts[row.seniority_level] = seniority_counts.get(row.seniority_level, 0) + 1
        if row.employee_type == "FTE":
            fte_count += 1
        else:
            contractor_count += 1

    summary = ", ".join(f"{count} {level}" for level, count in seniority_counts.items())
    roster = "\n".join(lines)

    return f"""Team Size: {len(team_rows)} ({fte_count} FTE, {contractor_count} Contractor)
Seniority Mix: {summary}

Roster:
{roster}"""

def build_sow_prompt(proj):
    """Build prompt for a sold project SOW document, including actual team roster."""
    skills = proj.required_skills if proj.required_skills else "General consulting"
    contract_val = proj.contract_value if proj.contract_value else 2000000
    headcount = proj.staffed_headcount if proj.staffed_headcount else 8
    duration_weeks = "N/A"
    if proj.start_date and proj.end_date:
        try:
            delta = (proj.end_date - proj.start_date).days
            duration_weeks = max(1, delta // 7)
        except:
            duration_weeks = 20

    # Query actual team
    team = get_project_team(proj.project_id)
    team_roster = format_team_roster(team)

    return f"""Generate a complete Statement of Work (SOW) document for this active engagement:

- **Project Name:** {proj.project_name}
- **Client Name:** {proj.client_name}
- **Region:** {proj.region}
- **Office:** {proj.office or 'N/A'}
- **Contract Value:** ${contract_val:,.0f}
- **Margin Target:** {proj.margin_target}%
- **Staffed Headcount:** {headcount}
- **Duration:** ~{duration_weeks} weeks
- **Status:** {proj.status}
- **Required Skills:** {skills}

**Current Team (use these exact names and roles in the Team Structure section):**
{team_roster}

Generate the full SOW document now. The Team Structure section must reflect the exact team listed above."""

# COMMAND ----------

proj_generated = 0
proj_errors = 0
proj_skipped = 0

for proj in projects:
    proj_ref = f"P{proj.project_id:03d}" if isinstance(proj.project_id, int) else str(proj.project_id)

    if proj_ref in existing_doc_ids:
        proj_skipped += 1
        continue

    try:
        user_prompt = build_sow_prompt(proj)

        response = client.chat.completions.create(
            messages=[
                {"role": "system", "content": SOW_SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            model=MODEL_NAME,
            max_tokens=4096,
            temperature=0.7
        )

        doc_content = response.choices[0].message.content.strip()
        doc_title = f"SOW: {proj.project_name}"
        file_name = f"sow_{proj_ref.lower()}.txt"
        file_path = f"{VOLUME_PATH}/sows/{file_name}"

        dbutils.fs.put(file_path, doc_content, overwrite=True)

        doc_escaped = doc_content.replace("'", "''")
        title_escaped = doc_title.replace("'", "''")

        spark.sql(f"""
            INSERT INTO {DOCUMENTS_TABLE}
            (document_id, document_type, reference_id, title, content, file_path, created_date)
            VALUES (
                {doc_id_counter}, 'sow', '{proj_ref}', '{title_escaped}',
                '{doc_escaped}', '{file_path}', CURRENT_DATE()
            )
        """)

        doc_id_counter += 1
        proj_generated += 1
        logger.info(f"Generated project document for {proj_ref}: {proj.project_name} ({len(doc_content)} chars)")
        time.sleep(DELAY_BETWEEN_CALLS)

    except Exception as e:
        proj_errors += 1
        logger.error(f"Error generating document for {proj_ref}: {e}")
        time.sleep(DELAY_BETWEEN_CALLS * 2)

print(f"\n=== SOLD PROJECTS COMPLETE ===")
print(f"Generated: {proj_generated}")
print(f"Skipped (already existed): {proj_skipped}")
print(f"Errors: {proj_errors}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 6c: Generate detailed RFP documents for Pipeline Proposals
# MAGIC
# MAGIC The 5 pipeline proposals (RFPs with status New/In Review) that appear in the RCC
# MAGIC need their own detailed RFP response documents. These are separate from the base
# MAGIC RFP documents generated in Step 6 — these are the fuller, more detailed versions
# MAGIC that power the "View Full RFP Document" modal in the Pipeline Proposals section.
# MAGIC
# MAGIC File naming: `pipeline_rfp_RFPXXX.txt` to distinguish from base `rfp_RFPXXX.txt`.

# COMMAND ----------

# Load pipeline proposals specifically
pipeline_rfps = spark.sql(f"""
SELECT
    RFP_ID,
    project_title,
    client_name,
    primary_industry,
    estimated_deal_value,
    rfp_status,
    total_positions_required,
    contractor_positions_required,
    project_duration_weeks,
    required_skills,
    project_region,
    assigned_partner
FROM {RFP_TABLE}
WHERE rfp_status IN ('New', 'In Review')
ORDER BY RFP_ID
""").collect()

print(f"Pipeline proposals to generate: {len(pipeline_rfps)}")
for r in pipeline_rfps:
    print(f"  RFP {r.RFP_ID}: {r.project_title} ({r.client_name}) — {r.rfp_status}")

# COMMAND ----------

PIPELINE_RFP_SYSTEM_PROMPT = """You are generating detailed, realistic Request for Proposal (RFP) documents that enterprise clients send to a professional services consulting firm. These are the full RFP documents that a consulting firm's team would review when building a staffing proposal.

Each RFP should be a comprehensive 1000-1500 word document structured as follows:

1. **Executive Summary (150-200 words):** Client overview with specific business context — why they are issuing this RFP now, what strategic initiative or pain point is driving it, what they've tried before, and their vision for the engagement outcome. Be highly specific to the client's industry.

2. **Scope of Work (200-250 words):** Detailed workstreams (4-6), each with a clear name, description, deliverables, and acceptance criteria. Reference specific technologies, platforms, and methodologies. Include integration requirements with the client's existing systems.

3. **Timeline and Milestones (150-200 words):** Phased approach (3-5 phases) with week ranges, key milestone deliverables, dependencies between phases, go-live criteria, and post-launch support expectations.

4. **Technical Requirements (200-250 words):** Detailed platform and tool requirements, data architecture specifications, security and compliance standards (SOC 2, HIPAA, PCI-DSS as appropriate), performance SLAs, integration APIs, and cloud infrastructure requirements. Must align with required skills.

5. **Team Requirements (150-200 words):** Specific roles needed with seniority expectations, required certifications, minimum years of experience per role, onsite/remote expectations, contractor allowance, and key personnel requirements (e.g., "Lead Architect must have 10+ years cloud migration experience").

6. **Evaluation Criteria (100-150 words):** Weighted scoring rubric — Technical Approach (30%), Team Qualifications (25%), Relevant Experience (25%), Commercial Terms (20%). Mandatory requirements that disqualify if not met. Reference check requirements.

7. **Commercial Terms (100-150 words):** Budget range, preferred billing model (T&M vs fixed-price vs blended), rate card expectations by seniority tier, invoicing cadence, payment terms, travel/expense policy, and IP ownership terms.

8. **Submission Instructions (80-100 words):** Response deadline, required format and page limits, point of contact, Q&A period, shortlist notification timeline, and oral presentation expectations.

Rules:
- Use the provided client name, industry, and details — do NOT change them
- Write in formal client-issued RFP language — this reads as if the CLIENT wrote it
- Include industry-specific compliance and regulatory requirements
- Make all dollar amounts, headcount, and timeline consistent with provided values
- Every sentence must contain actionable, specific information — no generic filler
- This document should be detailed enough that a consulting team could build a real staffing proposal from it"""

def build_pipeline_rfp_prompt(rfp):
    """Build prompt for a pipeline proposal RFP document."""
    skills = rfp.required_skills if rfp.required_skills else "General consulting"
    deal_value = rfp.estimated_deal_value if rfp.estimated_deal_value else 1500000
    duration = rfp.project_duration_weeks if rfp.project_duration_weeks else 16
    total_positions = rfp.total_positions_required if rfp.total_positions_required else 8
    contractor_positions = rfp.contractor_positions_required if rfp.contractor_positions_required else 2
    partner = rfp.assigned_partner if rfp.assigned_partner else "Not yet assigned"

    return f"""Generate a complete, detailed RFP document for this pipeline proposal:

- **RFP ID:** RFP{rfp.RFP_ID:03d}
- **Project Title:** {rfp.project_title}
- **Client Name:** {rfp.client_name}
- **Industry:** {rfp.primary_industry}
- **Status:** {rfp.rfp_status}
- **Estimated Deal Value:** ${deal_value:,.0f}
- **Project Duration:** {duration} weeks
- **Total Positions Required:** {total_positions} (including {contractor_positions} contractor positions)
- **Required Skills:** {skills}
- **Region:** {rfp.project_region or 'AMER'}
- **Assigned Partner:** {partner}

Generate the full RFP document now."""

# COMMAND ----------

pipeline_generated = 0
pipeline_errors = 0

for rfp in pipeline_rfps:
    rfp_ref = f"RFP{rfp.RFP_ID:03d}"
    pipeline_ref = f"PIPELINE_{rfp_ref}"

    # Check if already exists
    existing_check = spark.sql(f"""
        SELECT COUNT(*) as cnt FROM {DOCUMENTS_TABLE}
        WHERE reference_id = '{pipeline_ref}'
    """).collect()[0].cnt

    if existing_check > 0:
        print(f"  Skipping {pipeline_ref} (already exists)")
        continue

    try:
        user_prompt = build_pipeline_rfp_prompt(rfp)

        response = client.chat.completions.create(
            messages=[
                {"role": "system", "content": PIPELINE_RFP_SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            model=MODEL_NAME,
            max_tokens=4096,
            temperature=0.7
        )

        doc_content = response.choices[0].message.content.strip()
        doc_title = f"Pipeline RFP: {rfp.project_title}"
        file_name = f"pipeline_rfp_{rfp_ref.lower()}.txt"
        file_path = f"{VOLUME_PATH}/rfps/{file_name}"

        dbutils.fs.put(file_path, doc_content, overwrite=True)

        doc_escaped = doc_content.replace("'", "''")
        title_escaped = doc_title.replace("'", "''")

        spark.sql(f"""
            INSERT INTO {DOCUMENTS_TABLE}
            (document_id, document_type, reference_id, title, content, file_path, created_date)
            VALUES (
                {doc_id_counter}, 'pipeline_rfp', '{pipeline_ref}', '{title_escaped}',
                '{doc_escaped}', '{file_path}', CURRENT_DATE()
            )
        """)

        doc_id_counter += 1
        pipeline_generated += 1
        logger.info(f"Generated pipeline RFP document for {rfp_ref}: {rfp.project_title} ({len(doc_content)} chars)")
        time.sleep(DELAY_BETWEEN_CALLS)

    except Exception as e:
        pipeline_errors += 1
        logger.error(f"Error generating pipeline RFP for {rfp_ref}: {e}")
        time.sleep(DELAY_BETWEEN_CALLS * 2)

print(f"\n=== PIPELINE PROPOSALS COMPLETE ===")
print(f"Generated: {pipeline_generated}")
print(f"Errors: {pipeline_errors}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 6d: Generate team structures with role descriptions for Pipeline Proposals
# MAGIC
# MAGIC Generates a JSON team structure per pipeline RFP. Each structure includes:
# MAGIC - Recommended staffing model (insight, projected margin, seniority mix)
# MAGIC - Slot definitions with role_title, role_description, required_skills, seniority, hours
# MAGIC - Some slots pre-filled, some empty (for the "Find" button to fill via VSI)
# MAGIC
# MAGIC Stored in `documents_cfo` with `document_type = 'team_structure'`.

# COMMAND ----------

TEAM_STRUCTURE_SYSTEM_PROMPT = """You are generating a JSON team structure for a consulting engagement staffing proposal.

You MUST return ONLY valid JSON (no markdown, no code fences, no explanation). The JSON must follow this exact schema:

{
  "recommended_model": {
    "insight": "A 2-3 sentence staffing recommendation. Use <strong> tags for emphasis on key numbers.",
    "projected_margin": 35.0,
    "weekly_cost": 45000,
    "seniority_mix": "Balanced",
    "skill_coverage": 92,
    "skill_gap": "AI"
  },
  "slots": [
    {
      "slot": "Principal",
      "role_title": "Engagement Director",
      "role_description": "2-3 sentence description specific to THIS project.",
      "required_skills": ["Skill1", "Skill2", "Skill3"],
      "candidate": { "name": "Full Name", "match": 91, "cost_rate": 215, "margin": 28 },
      "hours": 10,
      "filled": true
    }
  ]
}

STRICT RULES — you MUST follow these exactly:

1. **Total slots** = the provided total_positions count
2. **Exactly 2 Contractor slots** — both must have filled=false, candidate=null, hours=30. Their role_titles MUST reference AI and SQL skills (e.g., "AI-Powered Testing Specialist", "AI/SQL Data Validation Engineer"). Their required_skills MUST include "AI" and "SQL".
3. **Exactly 1 empty FTE slot** — one non-contractor slot must have filled=false, candidate=null. This is the slot the user fills via "Find" button. Make it a Sr. Consultant or Consultant level.
4. **All other FTE slots are FILLED** — they must have filled=true with a realistic pre-filled candidate object containing: name (realistic full name), match (integer 85-96, NOT a decimal), cost_rate (by seniority: Principal=$200-230, Manager=$130-160, Sr. Consultant=$100-120, Consultant=$75-95), margin (25-48%, higher for junior).
5. **Seniority distribution**: 1 Principal (10 hrs/wk), 1-2 Managers (40 hrs/wk), remaining split across Sr. Consultant and Consultant (40 hrs/wk each).
6. **role_description** per slot must be 2-3 sentences specific to THIS RFP's industry, scope, and deliverables.
7. **required_skills** per slot drawn from the RFP's overall required_skills list.
8. **skill_gap** in recommended_model should be "AI" or "SQL" (the scarce skills the firm lacks internally).
9. **match scores MUST be integers between 85 and 96** (e.g., 91, not 0.91).

EXAMPLE (9 slots = 6 FTE filled + 1 FTE empty + 2 Contractors):
- Principal "Engagement Director" — FILLED, match=91, cost_rate=215, margin=28. 10 hrs.
- Manager "Cloud Migration Lead" — FILLED, match=94, cost_rate=140, margin=38. 40 hrs.
- Sr. Consultant "Cloud Infrastructure Architect" — FILLED, match=96, cost_rate=105, margin=42. 40 hrs.
- Sr. Consultant "Data Migration Engineer" — FILLED, match=92, cost_rate=110, margin=40. 40 hrs.
- Sr. Consultant "Cloud Monitoring Engineer" — EMPTY (the 1 Find slot). 40 hrs.
- Consultant "DevOps Engineer" — FILLED, match=88, cost_rate=78, margin=48. 40 hrs.
- Consultant "Application Specialist" — FILLED, match=85, cost_rate=82, margin=46. 40 hrs.
- Contractor "AI-Powered Migration Testing Specialist" — EMPTY, required_skills include AI and SQL. 30 hrs.
- Contractor "AI/SQL Data Validation Engineer" — EMPTY, required_skills include AI and SQL. 30 hrs.

Return ONLY the JSON object. No other text."""

def build_team_structure_prompt(rfp):
    """Build prompt for generating a team structure for a pipeline RFP."""
    skills = rfp.required_skills if rfp.required_skills else "General consulting"
    deal_value = rfp.estimated_deal_value if rfp.estimated_deal_value else 1500000
    duration = rfp.project_duration_weeks if rfp.project_duration_weeks else 16
    total_positions = rfp.total_positions_required if rfp.total_positions_required else 8
    contractor_positions = rfp.contractor_positions_required if rfp.contractor_positions_required else 2

    return f"""Generate a team structure JSON for this RFP:

- **RFP ID:** RFP{rfp.RFP_ID:03d}
- **Project Title:** {rfp.project_title}
- **Client Name:** {rfp.client_name}
- **Industry:** {rfp.primary_industry}
- **Estimated Deal Value:** ${deal_value:,.0f}
- **Project Duration:** {duration} weeks
- **Total Positions:** {total_positions} (including {contractor_positions} contractors)
- **Required Skills:** {skills}
- **Region:** {rfp.project_region or 'AMER'}

Return the JSON team structure now."""

# COMMAND ----------

import json as _json

team_generated = 0
team_errors = 0

for rfp in pipeline_rfps:
    rfp_ref = f"RFP{rfp.RFP_ID:03d}"
    team_ref = f"TEAM_{rfp_ref}"

    existing_check = spark.sql(f"""
        SELECT COUNT(*) as cnt FROM {DOCUMENTS_TABLE}
        WHERE reference_id = '{team_ref}'
    """).collect()[0].cnt

    if existing_check > 0:
        print(f"  Skipping {team_ref} (already exists)")
        continue

    try:
        user_prompt = build_team_structure_prompt(rfp)

        response = client.chat.completions.create(
            messages=[
                {"role": "system", "content": TEAM_STRUCTURE_SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            model=MODEL_NAME,
            max_tokens=4096,
            temperature=0.6  # Lower temp for structured JSON output
        )

        raw_content = response.choices[0].message.content.strip()

        # Strip markdown code fences if present
        if raw_content.startswith("```"):
            raw_content = raw_content.split("\n", 1)[1] if "\n" in raw_content else raw_content[3:]
            if raw_content.endswith("```"):
                raw_content = raw_content[:-3].strip()

        # Validate and normalize JSON
        team_data = _json.loads(raw_content)
        assert "recommended_model" in team_data, "Missing recommended_model"
        assert "slots" in team_data, "Missing slots"

        # Post-process: normalize field names the LLM might have varied
        for slot in team_data['slots']:
            if slot.get('candidate') and isinstance(slot['candidate'], dict):
                c = slot['candidate']
                # Normalize match field: LLM might use match_score, skill_match, score, etc.
                if 'match' not in c:
                    for alt_key in ['match_score', 'skill_match', 'score', 'match_grade']:
                        if alt_key in c:
                            c['match'] = c.pop(alt_key)
                            break
                    if 'match' not in c:
                        c['match'] = 90  # safe default
                # Ensure match is an integer 85-96
                if isinstance(c['match'], float):
                    c['match'] = int(c['match']) if c['match'] > 1 else int(c['match'] * 100)
                c['match'] = max(85, min(96, int(c['match'])))
                # Ensure cost_rate and margin exist
                if 'cost_rate' not in c:
                    c['cost_rate'] = 100
                if 'margin' not in c:
                    c['margin'] = 35

        filled_count = sum(1 for s in team_data['slots'] if s.get('filled'))
        empty_count = sum(1 for s in team_data['slots'] if not s.get('filled'))
        contractor_count = sum(1 for s in team_data['slots'] if s.get('slot') == 'Contractor')
        logger.info(f"Generated team structure for {rfp_ref}: {len(team_data['slots'])} slots ({filled_count} filled, {empty_count} empty, {contractor_count} contractors), margin={team_data['recommended_model'].get('projected_margin')}%")

        # Store as JSON string
        json_str = _json.dumps(team_data, ensure_ascii=False)
        doc_escaped = json_str.replace("'", "''")
        title_escaped = f"Team Structure: {rfp.project_title}".replace("'", "''")
        file_name = f"team_{rfp_ref.lower()}.json"
        file_path = f"{VOLUME_PATH}/rfps/{file_name}"

        dbutils.fs.put(file_path, json_str, overwrite=True)

        spark.sql(f"""
            INSERT INTO {DOCUMENTS_TABLE}
            (document_id, document_type, reference_id, title, content, file_path, created_date)
            VALUES (
                {doc_id_counter}, 'team_structure', '{team_ref}', '{title_escaped}',
                '{doc_escaped}', '{file_path}', CURRENT_DATE()
            )
        """)

        doc_id_counter += 1
        team_generated += 1
        time.sleep(DELAY_BETWEEN_CALLS)

    except _json.JSONDecodeError as je:
        team_errors += 1
        logger.error(f"Invalid JSON for {rfp_ref}: {je}\nRaw: {raw_content[:500]}")
        time.sleep(DELAY_BETWEEN_CALLS * 2)
    except Exception as e:
        team_errors += 1
        logger.error(f"Error generating team structure for {rfp_ref}: {e}")
        time.sleep(DELAY_BETWEEN_CALLS * 2)

print(f"\n=== TEAM STRUCTURES COMPLETE ===")
print(f"Generated: {team_generated}")
print(f"Errors: {team_errors}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 7: Verify

# COMMAND ----------

# Check documents table
doc_count_df = spark.sql(f"""
SELECT document_type, COUNT(*) as cnt, ROUND(AVG(LENGTH(content))) as avg_chars
FROM {DOCUMENTS_TABLE}
GROUP BY document_type
""")
display(doc_count_df)

# Check Volume files
files = dbutils.fs.ls(f"{VOLUME_PATH}/rfps/")
print(f"\nFiles in Volume rfps/: {len(files)}")
for f in files[:5]:
    print(f"  {f.name} ({f.size} bytes)")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 8: Sample document content

# COMMAND ----------

sample_doc = spark.sql(f"""
SELECT document_id, reference_id, title, LEFT(content, 500) as content_preview
FROM {DOCUMENTS_TABLE}
WHERE document_type = 'rfp'
LIMIT 3
""")
display(sample_doc)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Next Steps
# MAGIC
# MAGIC After this notebook runs successfully:
# MAGIC 1. Create `documents_vsi` Vector Search Index over `documents_cfo.content`
# MAGIC 2. The agent (Tier 3b) will query this VSI to retrieve relevant RFP sections
# MAGIC 3. Future: Add SOW and project history documents to the same Volume and table
