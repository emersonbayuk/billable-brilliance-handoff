# app.py - Flask Application with Real Databricks Integration
from flask import Flask, render_template, jsonify, request, redirect, url_for, Response
import logging
import os
import traceback

# Configure logging first
logging.basicConfig(level=logging.INFO)
log = logging.getLogger('werkzeug')
log.setLevel(logging.ERROR)

# Initialize Flask app FIRST
app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'your-secret-key-here')

# ---------------------------------------------------------------------------
# Deployment configuration
# All values are overridable via environment variables so the app is portable
# across Unity Catalog catalogs/schemas and Databricks workspaces. Defaults
# match the original demo so the app also runs unchanged in that environment.
# ---------------------------------------------------------------------------
CATALOG = os.environ.get('DATABRICKS_CATALOG', 'financial_services')
SCHEMA = os.environ.get('DATABRICKS_SCHEMA', 'billable_brilliance')
CATALOG_SCHEMA = f"{CATALOG}.{SCHEMA}"


def _default_serving_base_url():
    """Workspace-relative Foundation Model serving route, derived from DATABRICKS_HOST."""
    host = os.environ.get('DATABRICKS_HOST', '')
    if host and not host.startswith('http'):
        host = f"https://{host}"
    return f"{host.rstrip('/')}/serving-endpoints" if host else ''


# Foundation Model (Claude) serving — defaults to Databricks-hosted FM API endpoints.
LLM_BASE_URL = os.environ.get('LLM_BASE_URL') or _default_serving_base_url()
LLM_MODEL_OPUS = os.environ.get('LLM_MODEL_OPUS', 'databricks-claude-opus-4-6')
LLM_MODEL_SONNET = os.environ.get('LLM_MODEL_SONNET', 'databricks-claude-sonnet-4-6')

# Embedded AI/BI dashboard id (set by the bundle to the deployed dashboard).
DASHBOARD_ID = os.environ.get('DASHBOARD_ID', '')

# Genie Space id. Prefer the env var; otherwise fall back to the `_app_config`
# table written by the Genie-setup notebook, so the app self-discovers the space
# created by the data-generation job without needing a redeploy.
_genie_space_id_cache = None


def get_genie_space_id():
    global _genie_space_id_cache
    env_val = os.environ.get('GENIE_SPACE_ID')
    if env_val:
        return env_val
    if _genie_space_id_cache is not None:
        return _genie_space_id_cache
    try:
        from utils import get_workspace_client, get_warehouse_id
        wc = get_workspace_client()
        wid = get_warehouse_id()
        if wc and wid:
            resp = wc.statement_execution.execute_statement(
                warehouse_id=wid,
                statement=f"SELECT value FROM {CATALOG_SCHEMA}._app_config WHERE key = 'genie_space_id'",
                wait_timeout="30s",
            )
            if resp.result and resp.result.data_array:
                _genie_space_id_cache = resp.result.data_array[0][0]
    except Exception as e:
        logging.warning(f"Could not look up genie_space_id from _app_config: {e}")
    return _genie_space_id_cache

# Now import our custom utilities (after Flask app is defined)
try:
    from utils import (
        initialize_databricks,
        test_databricks_connection,
        get_rfp_list,
        get_project_details,
        find_talent_matches,
        format_skills_for_display
    )
    UTILS_AVAILABLE = True
except ImportError as e:
    logging.error(f"Utils import failed: {e}")
    UTILS_AVAILABLE = False

# Initialize Databricks on startup - using modern Flask pattern
def initialize_app():
    """Initialize Databricks connections when the app starts"""
    if not UTILS_AVAILABLE:
        logging.warning("⚠️  Utils not available - running with mock data only")
        return
        
    logger = logging.getLogger(__name__)
    logger.info("🚀 Initializing Billable Brilliance application...")
    
    try:
        success = initialize_databricks()
        if success:
            logger.info("✅ Databricks initialization successful")
        else:
            logger.warning("⚠️  Databricks initialization failed - running with limited functionality")
    except Exception as e:
        logger.error(f"Error during initialization: {e}")

# Call initialization immediately when module loads
with app.app_context():
    initialize_app()

# ===========================
# DEBUG ROUTES (for testing)
# ===========================

@app.route('/test')
def test():
    return "✅ Flask is working!"

@app.route('/test-imports')
def test_imports():
    if UTILS_AVAILABLE:
        return "✅ Utils imports working!"
    else:
        return "❌ Utils import failed - check utils folder structure"

# ===========================
# ROUTES - PAGE RENDERING
# ===========================

@app.route('/')
def home():
    """Home page with navigation dashboard"""
    try:
        return render_template('home.html')
    except Exception as e:
        logging.error(f"Error rendering home.html: {e}")
        logging.error(traceback.format_exc())
        return f"Error: {e}", 500

@app.route('/talent-matching')
def talent_matching():
    """Resource Talent Matching page"""
    return render_template('talent-matching.html')

@app.route('/analytics')
def analytics():
    """Embedded AI/BI dashboard for business leaders."""
    embed_url = ''
    try:
        from utils import get_workspace_client
        wc = get_workspace_client()
        host = (os.environ.get('DATABRICKS_HOST') or (wc.config.host if wc else '') or '').rstrip('/')
        if host and not host.startswith('http'):
            host = f"https://{host}"
        ws_id = wc.get_workspace_id() if wc else ''
        if host and DASHBOARD_ID:
            embed_url = f"{host}/embed/dashboardsv3/{DASHBOARD_ID}?o={ws_id}"
    except Exception as e:
        logging.warning(f"Could not build dashboard embed URL: {e}")
    return render_template('analytics.html', embed_url=embed_url)

@app.route('/review-team')
def review_team():
    """Review selected team composition and statistics"""
    return render_template('review-team.html')

@app.route('/genie-chat')
def genie_chat():
    """Genie AI chatbot for team insights"""
    return render_template('genie-chat.html')

@app.route('/resource-management')
def resource_management():
    """Resource Management - unstaffed deals and bench consultants"""
    return render_template('resource-management.html')

# ===========================
# API ROUTES - DATA ENDPOINTS
# ===========================

@app.route('/api/status')
def api_status():
    """Health check and system status endpoint"""
    try:
        # Test Databricks connection
        connection_status = test_databricks_connection()
        
        return jsonify({
            'status': 'healthy',
            'service': 'Billable Brilliance API',
            'version': '2.0.0',
            'databricks_status': connection_status['status'],
            'databricks_details': connection_status.get('details', {})
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'service': 'Billable Brilliance API',
            'message': str(e)
        }), 500

@app.route('/debug-sql')
def debug_sql():
    try:
        from utils import get_workspace_client, get_warehouse_id
        
        workspace_client = get_workspace_client()
        warehouse_id = get_warehouse_id()
        
        if not workspace_client or not warehouse_id:
            return "❌ No workspace client or warehouse ID"
        
        # Test the exact SQL query
        response = workspace_client.statement_execution.execute_statement(
            warehouse_id=warehouse_id,
            statement=f"SELECT COUNT(*) as count FROM {CATALOG_SCHEMA}.rfp_extract_structured",
            wait_timeout="30s"
        )
        
        if response.result and response.result.data_array:
            count = response.result.data_array[0][0]
            return f"✅ Table accessible - {count} rows found"
        else:
            return "❌ No data returned from table"
            
    except Exception as e:
        return f"❌ SQL test failed: {e}"

@app.route('/debug-table')
def debug_table():
    try:
        from utils import get_workspace_client, get_warehouse_id
        
        workspace_client = get_workspace_client()
        warehouse_id = get_warehouse_id()
        
        debug_info = []
        
        # Test 1: Check if table exists
        try:
            response = workspace_client.statement_execution.execute_statement(
                warehouse_id=warehouse_id,
                statement=f"SHOW TABLES IN {CATALOG_SCHEMA}",
                wait_timeout="30s"
            )
            
            if response.result and response.result.data_array:
                tables = [row[1] for row in response.result.data_array]  # table names
                debug_info.append(f"✅ Tables found: {tables}")
                
                if 'rfp_extract_structured' in tables:
                    debug_info.append("✅ rfp_extract_structured table exists")
                else:
                    debug_info.append("❌ rfp_extract_structured table NOT found")
            else:
                debug_info.append(f"❌ No tables found in {CATALOG_SCHEMA}")
                
        except Exception as e:
            debug_info.append(f"❌ Table check failed: {e}")
        
        # Test 2: Check table structure
        try:
            response = workspace_client.statement_execution.execute_statement(
                warehouse_id=warehouse_id,
                statement=f"DESCRIBE {CATALOG_SCHEMA}.rfp_extract_structured",
                wait_timeout="30s"
            )
            
            if response.result and response.result.data_array:
                columns = [row[0] for row in response.result.data_array]
                debug_info.append(f"✅ Table columns: {columns}")
            else:
                debug_info.append("❌ Could not describe table")
                
        except Exception as e:
            debug_info.append(f"❌ Describe table failed: {e}")
        
        # Test 3: Try a simple SELECT
        try:
            response = workspace_client.statement_execution.execute_statement(
                warehouse_id=warehouse_id,
                statement=f"SELECT * FROM {CATALOG_SCHEMA}.rfp_extract_structured LIMIT 1",
                wait_timeout="30s"
            )
            
            if response.result and response.result.data_array:
                debug_info.append(f"✅ Sample data found: {len(response.result.data_array)} rows")
                debug_info.append(f"Sample row: {response.result.data_array[0]}")
            else:
                debug_info.append("❌ No data in table")
                
        except Exception as e:
            debug_info.append(f"❌ SELECT failed: {e}")
        
        return "<br>".join(debug_info)
        
    except Exception as e:
        return f"❌ Debug failed: {e}"
    
    
# ===========================
# RCC (Resource Command Center) DATA ENDPOINTS
# ===========================
# CATALOG_SCHEMA is defined once at the top of this module from env vars.

@app.route('/api/rcc/projects')
def api_rcc_projects():
    """Get active projects with margins and staffing metrics for the RCC overview."""
    try:
        from utils import get_workspace_client, get_warehouse_id

        workspace_client = get_workspace_client()
        warehouse_id = get_warehouse_id()

        if not workspace_client or not warehouse_id:
            return jsonify({'status': 'fallback', 'message': 'Databricks not available'}), 200

        query = f"""
        SELECT
          p.project_id,
          p.project_name,
          p.client_name,
          p.partner_name,
          p.region,
          p.office,
          p.contract_value,
          p.margin_target,
          p.actual_margin,
          p.staffed_headcount,
          p.status,
          CEIL(DATEDIFF(p.end_date, p.start_date) / 7) AS duration_weeks,
          GREATEST(0, CEIL(DATEDIFF(p.end_date, CURRENT_DATE()) / 7)) AS weeks_remaining,
          COALESCE(sm.senior_pct, 0) AS senior_mix_pct
        FROM {CATALOG_SCHEMA}.projects_cfo p
        LEFT JOIN (
          SELECT project_id,
            ROUND(SUM(CASE WHEN seniority_level IN ('Principal', 'Senior Manager') THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 0) AS senior_pct
          FROM {CATALOG_SCHEMA}.project_staffing_cfo
          WHERE is_active = TRUE
          GROUP BY project_id
        ) sm ON p.project_id = sm.project_id
        WHERE p.status = 'Active'
        ORDER BY p.actual_margin ASC
        """

        response = workspace_client.statement_execution.execute_statement(
            warehouse_id=warehouse_id,
            statement=query,
            wait_timeout="30s"
        )

        data_array = response.result.data_array if response.result and response.result.data_array else None

        if not (response.result and data_array):
            logging.warning(f"RCC projects query returned no data")
            return jsonify({'status': 'fallback', 'message': 'Query returned no data'}), 200

        projects = []
        for row in data_array:
            try:
                projects.append({
                    'id': f"P{int(float(row[0])):03d}" if row[0] else f"P{len(projects)+1:03d}",
                    'project_name': str(row[1] or ''),
                    'client_name': str(row[2] or ''),
                    'partner_name': str(row[3] or ''),
                    'region': str(row[4] or 'AMER'),
                    'office': str(row[5] or ''),
                    'contract_value': float(row[6] or 0),
                    'margin_target': float(row[7] or 35),
                    'actual_margin': float(row[8] or 0),
                    'headcount': int(float(row[9] or 0)),
                    'status': str(row[10] or 'Active'),
                    'duration_weeks': int(float(row[11] or 16)),
                    'weeks_remaining': int(float(row[12] or 0)),
                    'senior_mix_pct': float(row[13] or 0),
                })
            except Exception as row_err:
                logging.error(f"RCC: Error parsing project row {row}: {row_err}")

        logging.info(f"RCC: Loaded {len(projects)} active projects from Databricks")
        return jsonify({'status': 'success', 'data': projects, 'source': 'databricks'})

    except Exception as e:
        logging.error(f"Error in /api/rcc/projects: {e}")
        return jsonify({'status': 'fallback', 'message': str(e)}), 200


@app.route('/api/rcc/rfps')
def api_rcc_rfps():
    """Get unstaffed RFPs with urgency data for the RCC Pipeline Proposals section."""
    try:
        from utils import get_workspace_client, get_warehouse_id

        workspace_client = get_workspace_client()
        warehouse_id = get_warehouse_id()

        if not workspace_client or not warehouse_id:
            return jsonify({'status': 'fallback', 'message': 'Databricks not available'}), 200

        query = f"""
        SELECT
          RFP_ID,
          project_title,
          client_name,
          primary_industry,
          estimated_deal_value,
          DATEDIFF(CURRENT_DATE(), received_date) AS days_waiting,
          rfp_status,
          total_positions_required,
          contractor_positions_required,
          assigned_partner,
          required_skills,
          project_region
        FROM {CATALOG_SCHEMA}.rfp_extract_structured_cfo
        WHERE rfp_status IN ('New', 'In Review')
          AND received_date IS NOT NULL
        ORDER BY DATEDIFF(CURRENT_DATE(), received_date) DESC
        """

        response = workspace_client.statement_execution.execute_statement(
            warehouse_id=warehouse_id,
            statement=query,
            wait_timeout="30s"
        )

        rfp_data_array = response.result.data_array if response.result and response.result.data_array else None

        if not (response.result and rfp_data_array):
            logging.warning(f"RCC RFPs query returned no data")
            return jsonify({'status': 'fallback', 'message': 'Query returned no data'}), 200

        rfps = []
        for row in rfp_data_array:
            try:
                # Parse required_skills — comes back as string like '["Cloud Migration","AI"]'
                skills_raw = row[10] or ''
                if isinstance(skills_raw, str):
                    skills_raw = skills_raw.strip("[]")
                    skills_list = [s.strip().strip("'\"") for s in skills_raw.split(",") if s.strip()]
                elif isinstance(skills_raw, list):
                    skills_list = skills_raw
                else:
                    skills_list = []

                rfps.append({
                    'id': f"RFP{int(float(row[0])):03d}" if row[0] else f"RFP{len(rfps)+1:03d}",
                    'project_title': str(row[1] or ''),
                    'client_name': str(row[2] or ''),
                    'industry': str(row[3] or ''),
                    'estimated_deal_value': float(row[4] or 0),
                    'days_waiting': int(float(row[5] or 0)),
                    'status': str(row[6] or 'New'),
                    'total_positions': int(float(row[7] or 0)),
                    'contractor_positions': int(float(row[8] or 0)),
                    'assigned_partner': str(row[9] or ''),
                    'required_skills': skills_list,
                    'region': str(row[11] or 'AMER'),
                })
            except Exception as row_err:
                logging.error(f"RCC: Error parsing RFP row {row}: {row_err}")

        logging.info(f"RCC: Loaded {len(rfps)} unstaffed RFPs from Databricks")
        return jsonify({'status': 'success', 'data': rfps, 'source': 'databricks'})

    except Exception as e:
        logging.error(f"Error in /api/rcc/rfps: {e}")
        return jsonify({'status': 'fallback', 'message': str(e)}), 200


@app.route('/api/rcc/projects/<int:project_id>/staffing')
def api_rcc_project_staffing(project_id):
    """Get staffing detail for a specific project including per-seat margins."""
    try:
        from utils import get_workspace_client, get_warehouse_id

        workspace_client = get_workspace_client()
        warehouse_id = get_warehouse_id()

        if not workspace_client or not warehouse_id:
            return jsonify({'status': 'fallback', 'message': 'Databricks not available'}), 200

        # First get the project info (including senior_mix_pct)
        project_query = f"""
        SELECT p.project_id, p.project_name, p.client_name, p.partner_name, p.region, p.office,
               p.contract_value, p.margin_target, p.actual_margin, p.staffed_headcount, p.status,
               CEIL(DATEDIFF(p.end_date, p.start_date) / 7) AS duration_weeks,
               GREATEST(0, CEIL(DATEDIFF(p.end_date, CURRENT_DATE()) / 7)) AS weeks_remaining,
               COALESCE(sm.senior_pct, 0) AS senior_mix_pct
        FROM {CATALOG_SCHEMA}.projects_cfo p
        LEFT JOIN (
          SELECT project_id,
            ROUND(SUM(CASE WHEN seniority_level IN ('Principal', 'Senior Manager') THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 0) AS senior_pct
          FROM {CATALOG_SCHEMA}.project_staffing_cfo
          WHERE is_active = TRUE
          GROUP BY project_id
        ) sm ON p.project_id = sm.project_id
        WHERE p.project_id = {project_id}
        """

        proj_response = workspace_client.statement_execution.execute_statement(
            warehouse_id=warehouse_id,
            statement=project_query,
            wait_timeout="30s"
        )

        project_data = None
        proj_data_array = proj_response.result.data_array if proj_response.result and proj_response.result.data_array else None

        if proj_response.result and proj_data_array:
            r = proj_data_array[0]
            project_data = {
                'id': f"P{int(float(r[0])):03d}" if r[0] else f"P{project_id}",
                'project_name': str(r[1] or ''),
                'client_name': str(r[2] or ''),
                'partner_name': str(r[3] or ''),
                'region': str(r[4] or 'AMER'),
                'office': str(r[5] or ''),
                'contract_value': float(r[6] or 0),
                'margin_target': float(r[7] or 35),
                'actual_margin': float(r[8] or 0),
                'headcount': int(float(r[9] or 0)),
                'status': str(r[10] or 'Active'),
                'duration_weeks': int(float(r[11] or 16)),
                'weeks_remaining': int(float(r[12] or 0)),
                'senior_mix_pct': float(r[13] or 0),
            }

        if not project_data:
            return jsonify({'status': 'fallback', 'message': 'Project not found'}), 200

        # Now get the staffing data
        staffing_query = f"""
        SELECT
          ps.staffing_id,
          ps.employee_name,
          ps.role_on_project,
          ps.seniority_level,
          ps.cost_rate,
          ps.billing_rate,
          ps.staffing_margin,
          ps.hours_per_week,
          ps.employee_type,
          CASE WHEN ps.staffing_margin < 25 THEN TRUE ELSE FALSE END AS flagged
        FROM {CATALOG_SCHEMA}.project_staffing_cfo ps
        JOIN {CATALOG_SCHEMA}.projects_cfo p ON ps.project_id = p.project_id
        WHERE ps.project_id = {project_id} AND ps.is_active = TRUE
        ORDER BY ps.staffing_margin ASC
        """

        staff_response = workspace_client.statement_execution.execute_statement(
            warehouse_id=warehouse_id,
            statement=staffing_query,
            wait_timeout="30s"
        )

        staff_list = []
        staff_data_array = staff_response.result.data_array if staff_response.result and staff_response.result.data_array else None

        if staff_response.result and staff_data_array:
            for row in staff_data_array:
                try:
                    staff_list.append({
                        'id': f"S{int(float(row[0])):03d}" if row[0] else f"S{len(staff_list)+1}",
                        'name': str(row[1] or ''),
                        'role': str(row[2] or ''),
                        'seniority': str(row[3] or ''),
                        'cost_rate': float(row[4] or 0),
                        'billing_rate': float(row[5] or 0),
                        'margin': round(float(row[6] or 0), 1),
                        'hours_per_week': float(row[7] or 40),
                        'flagged': str(row[9]).lower() == 'true' if row[9] is not None else False,
                    })
                except Exception as row_err:
                    logging.error(f"RCC: Error parsing staff row {row}: {row_err}")

        # Generate AI insight from the data
        margin_gap = project_data['margin_target'] - project_data['actual_margin']
        senior_count = sum(1 for s in staff_list if s['seniority'] in ('Principal', 'Senior Manager'))
        total_count = len(staff_list)
        senior_pct = round(senior_count * 100 / total_count) if total_count else 0
        flagged_count = sum(1 for s in staff_list if s.get('flagged', False))

        if margin_gap > 0:
            # Find cost range of flagged (senior) resources
            flagged_staff = [s for s in staff_list if s.get('flagged', False)]
            if flagged_staff:
                cost_low = min(s['cost_rate'] for s in flagged_staff)
                cost_high = max(s['cost_rate'] for s in flagged_staff)
                cost_range = f"${cost_low:.0f}-{cost_high:.0f}/hr cost"
            else:
                cost_range = "high senior rates"

            # Find the effective billing rate
            billing_rates = [s['billing_rate'] for s in staff_list if s['billing_rate'] > 0]
            avg_billing = sum(billing_rates) / len(billing_rates) if billing_rates else 0

            recovery_low = min(margin_gap + 2, 15)
            recovery_high = min(margin_gap + 5, 18)

            ai_insight = (
                f"This project's margin is <strong>{margin_gap:.0f} points below</strong> the "
                f"{project_data['margin_target']:.0f}% target. Root cause: <strong>{senior_pct}% of staffed hours</strong> "
                f"are billed at Principal or Senior Manager rates ({cost_range}) on a fixed-price contract "
                f"that assumed a balanced seniority mix. The effective billing rate per seat is only ${avg_billing:.0f}/hr. "
                f"Replacing {flagged_count} senior resource{'s' if flagged_count != 1 else ''} with skill-matched "
                f"Consultants or Sr. Consultants would recover an estimated "
                f"<strong>{recovery_low:.0f}-{recovery_high:.0f} margin points</strong>, "
                f"bringing the project near its {project_data['margin_target']:.0f}% target."
            )
        else:
            ai_insight = (
                f"This project is performing <strong>at or above</strong> the {project_data['margin_target']:.0f}% "
                f"margin target with an actual margin of {project_data['actual_margin']:.0f}%. "
                f"The current staffing mix is well-balanced."
            )

        result = {
            'project': project_data,
            'staff': staff_list,
            'ai_insight': ai_insight,
        }

        logging.info(f"RCC: Loaded staffing for project {project_id} ({len(staff_list)} members)")
        return jsonify({'status': 'success', 'data': result, 'source': 'databricks'})

    except Exception as e:
        logging.error(f"Error in /api/rcc/projects/{project_id}/staffing: {e}")
        logging.error(traceback.format_exc())
        return jsonify({'status': 'fallback', 'message': str(e)}), 200


SENIORITY_RANK = {
    'Principal': 6,
    'Senior Manager': 5,
    'Manager': 4,
    'Senior Consultant': 3,
    'Consultant': 2,
    'Associate': 1,
}

@app.route('/api/rcc/projects/<int:project_id>/swap-candidates', methods=['POST'])
def api_rcc_swap_candidates(project_id):
    """Get real swap candidate recommendations for a flagged staff member via Vector Search."""
    import time as _time
    t_start = _time.time()

    try:
        data = request.get_json() or {}
        staff_id_raw = data.get('staff_id', '')
        staffing_id = int(staff_id_raw.replace('S', '').replace('s', ''))
        logging.info(f"RCC Swap: Request for staff_id={staff_id_raw} on project_id={project_id}")

        from utils import get_workspace_client, get_warehouse_id, get_vector_search_client
        from utils.databricks_client import VECTOR_SEARCH_CONFIG
        from utils.talent_matching import calculate_match_grade

        workspace_client = get_workspace_client()
        warehouse_id = get_warehouse_id()
        vs_client = get_vector_search_client()

        if not workspace_client or not warehouse_id:
            logging.error("RCC Swap: Databricks workspace client or warehouse not available")
            return jsonify({'status': 'fallback', 'message': 'Databricks not available'}), 200

        if not vs_client:
            logging.error("RCC Swap: Vector Search client not available")
            return jsonify({'status': 'fallback', 'message': 'Vector Search not available'}), 200

        # Step 1: Get flagged employee's details
        flagged_query = f"""
        SELECT
            ps.employee_name,
            ps.seniority_level,
            ps.billing_rate,
            ps.cost_rate,
            e.skills
        FROM {CATALOG_SCHEMA}.project_staffing_cfo ps
        JOIN {CATALOG_SCHEMA}.employees_cfo e ON ps.employee_id = e.employee_id
        WHERE ps.staffing_id = {staffing_id} AND ps.is_active = TRUE
        """
        flagged_resp = workspace_client.statement_execution.execute_statement(
            warehouse_id=warehouse_id, statement=flagged_query, wait_timeout="15s"
        )
        flagged_data = flagged_resp.result.data_array if flagged_resp.result and flagged_resp.result.data_array else None
        if not flagged_data:
            logging.error(f"RCC Swap: No staffing record found for staffing_id={staffing_id}")
            return jsonify({'status': 'fallback', 'message': 'Staff member not found'}), 200

        flagged_row = flagged_data[0]
        flagged_name = str(flagged_row[0] or '')
        flagged_seniority = str(flagged_row[1] or '')
        project_billing_rate = float(flagged_row[2] or 0)
        flagged_cost = float(flagged_row[3] or 0)
        flagged_skills_raw = str(flagged_row[4] or '')
        # Convert skills string to search text: '["Cloud", "AWS"]' → 'Cloud AWS'
        skills_text = flagged_skills_raw.replace('[', '').replace(']', '').replace('"', '').replace("'", '').replace(',', ' ')

        logging.info(f"RCC Swap: Flagged employee — {flagged_name} ({flagged_seniority}, cost=${flagged_cost}/hr, skills={skills_text[:80]})")

        # Step 2: Query employees_vsi with skills
        t_vsi = _time.time()
        endpoint_name = VECTOR_SEARCH_CONFIG['endpoint_name']
        employees_index = VECTOR_SEARCH_CONFIG['employees_index']
        employee_index = vs_client.get_index(endpoint_name=endpoint_name, index_name=employees_index)

        search_results = employee_index.similarity_search(
            query_text=skills_text,
            columns=["employee_id", "full_name", "position", "service_line", "region", "skills", "hourly_rate", "profit_margin"],
            num_results=15
        )
        results_data = search_results.get('result', {}).get('data_array', [])
        logging.info(f"RCC Swap: VSI query → returned {len(results_data)} results in {_time.time()-t_vsi:.2f}s")

        if not results_data:
            logging.warning("RCC Swap: VSI returned no results")
            return jsonify({'status': 'fallback', 'message': 'No VSI results'}), 200

        # Extract similarity scores and employee IDs
        vsi_candidates = []
        similarity_scores = []
        for row in results_data:
            if isinstance(row, (list, tuple)) and len(row) >= 9:
                emp_id = int(float(row[0]))
                score = float(row[8])
                similarity_scores.append(score)
                vsi_candidates.append({
                    'employee_id': emp_id,
                    'full_name': str(row[1] or ''),
                    'position': str(row[2] or ''),
                    'skills_raw': str(row[5] or ''),
                    'hourly_rate': float(row[6] or 0),
                    'profit_margin': float(row[7] or 0),
                    'similarity_score': score,
                })

        # Step 3: SQL enrich with employees_cfo for cost_rate, seniority, availability
        t_sql = _time.time()
        emp_ids = [c['employee_id'] for c in vsi_candidates]
        ids_str = ','.join(str(eid) for eid in emp_ids)

        enrich_query = f"""
        SELECT employee_id, seniority_level, cost_rate, is_available, bench_start_date
        FROM {CATALOG_SCHEMA}.employees_cfo
        WHERE employee_id IN ({ids_str})
        """
        enrich_resp = workspace_client.statement_execution.execute_statement(
            warehouse_id=warehouse_id, statement=enrich_query, wait_timeout="15s"
        )
        enrich_data = enrich_resp.result.data_array if enrich_resp.result and enrich_resp.result.data_array else []
        logging.info(f"RCC Swap: Enriched {len(enrich_data)} candidates from employees_cfo in {_time.time()-t_sql:.2f}s")

        # Build lookup
        enrich_map = {}
        for row in enrich_data:
            eid = int(float(row[0]))
            enrich_map[eid] = {
                'seniority_level': str(row[1] or ''),
                'cost_rate': float(row[2] or 0),
                'is_available': str(row[3]).lower() == 'true' if row[3] is not None else False,
                'bench_start_date': str(row[4] or ''),
            }

        # Step 4: Filter and compute
        flagged_rank = SENIORITY_RANK.get(flagged_seniority, 6)
        filtered = []

        for c in vsi_candidates:
            enriched = enrich_map.get(c['employee_id'])
            if not enriched:
                continue
            # Note: available filter removed for demo purposes — show all skill-matched candidates
            # Filter: seniority must be strictly less than flagged resource
            candidate_rank = SENIORITY_RANK.get(enriched['seniority_level'], 0)
            if candidate_rank >= flagged_rank:
                continue

            # Compute new margin: (billing_rate - candidate_cost) / billing_rate * 100
            candidate_cost = enriched['cost_rate']
            if project_billing_rate > 0:
                new_margin = round((project_billing_rate - candidate_cost) / project_billing_rate * 100, 1)
            else:
                new_margin = round(enriched.get('cost_rate', 0), 1)

            # Parse skills
            skills_raw = c['skills_raw']
            try:
                import json as _json
                skills_list = _json.loads(skills_raw) if skills_raw.startswith('[') else [s.strip().strip("'\"") for s in skills_raw.strip("[]").split(",") if s.strip()]
            except:
                skills_list = [s.strip().strip("'\"") for s in skills_raw.strip("[]").split(",") if s.strip()]

            # Grade from percentile
            grade = calculate_match_grade(c['similarity_score'], similarity_scores)

            # Availability string
            bench_date = enriched['bench_start_date']
            availability = "Available now" if not bench_date or bench_date <= str(__import__('datetime').date.today()) else f"Available {bench_date}"

            # Grade rank for sorting (higher is better)
            grade_rank = {'A+': 9, 'A': 8, 'B+': 7, 'B': 6, 'C+': 5, 'C': 4, 'D+': 3, 'D': 2, 'F': 1}

            filtered.append({
                'id': f"C{c['employee_id']}",
                'name': c['full_name'],
                'seniority': enriched['seniority_level'],
                'skill_match': grade,
                'cost_rate': candidate_cost,
                'new_margin': new_margin,
                'skills': skills_list,
                'availability': availability,
                '_grade_rank': grade_rank.get(grade, 0),
            })

        logging.info(f"RCC Swap: After filters (seniority < {flagged_seniority}) → {len(filtered)} candidates remain")

        # Sort by match grade (best grade first), then by margin as tiebreaker
        filtered.sort(key=lambda x: (x['_grade_rank'], x['new_margin']), reverse=True)
        top_candidates = filtered[:3]

        # Clean up internal sort key
        for c in top_candidates:
            del c['_grade_rank']

        if top_candidates:
            logging.info(f"RCC Swap: Top candidate — {top_candidates[0]['name']} ({top_candidates[0]['seniority']}, cost=${top_candidates[0]['cost_rate']}, new_margin={top_candidates[0]['new_margin']}%, grade={top_candidates[0]['skill_match']})")

        t_total = _time.time() - t_start
        logging.info(f"RCC Swap: Returning {len(top_candidates)} candidates for {staff_id_raw} (total time: {t_total:.2f}s)")

        return jsonify({
            'status': 'success',
            'data': top_candidates,
            'source': 'databricks',
            'flagged_employee': flagged_name,
            'timing_ms': round(t_total * 1000),
        })

    except Exception as e:
        logging.error(f"RCC Swap: Error — {e}")
        logging.error(traceback.format_exc())
        return jsonify({'status': 'fallback', 'message': str(e)}), 200


@app.route('/api/rcc/explain-swap', methods=['POST'])
def api_rcc_explain_swap():
    """Generate an AI explanation for why a candidate is a good swap for a flagged resource."""
    import time as _time
    t_start = _time.time()

    try:
        data = request.get_json() or {}
        candidate_id = data.get('candidate_id', '')  # e.g., "C1025"
        staff_id = data.get('staff_id', '')  # e.g., "S1001"
        project_id_str = data.get('project_id', '')  # e.g., "P001"

        emp_id = int(candidate_id.replace('C', '').replace('c', ''))
        staffing_id = int(staff_id.replace('S', '').replace('s', ''))
        project_num = int(project_id_str.replace('P', '').replace('p', ''))

        logging.info(f"RCC Explain: candidate={candidate_id}, staff={staff_id}, project={project_id_str}")

        from utils import get_workspace_client, get_warehouse_id
        workspace_client = get_workspace_client()
        warehouse_id = get_warehouse_id()

        if not workspace_client or not warehouse_id:
            return jsonify({'status': 'fallback', 'message': 'Databricks not available'}), 200

        # 1. Get candidate biography + profile
        t_sql = _time.time()
        candidate_query = f"""
        SELECT e.full_name, e.position, e.seniority_level, e.service_line, e.location,
               e.cost_rate, e.billing_rate, e.skills,
               base.biography
        FROM {CATALOG_SCHEMA}.employees_cfo e
        LEFT JOIN {CATALOG_SCHEMA}.employees base ON e.employee_id = base.employee_id
        WHERE e.employee_id = {emp_id}
        """
        cand_resp = workspace_client.statement_execution.execute_statement(
            warehouse_id=warehouse_id, statement=candidate_query, wait_timeout="15s"
        )
        cand_row = cand_resp.result.data_array[0] if cand_resp.result and cand_resp.result.data_array else None
        if not cand_row:
            return jsonify({'status': 'fallback', 'message': 'Candidate not found'}), 200

        candidate_name = str(cand_row[0] or '')
        candidate_position = str(cand_row[1] or '')
        candidate_seniority = str(cand_row[2] or '')
        candidate_cost = float(cand_row[5] or 0)
        candidate_skills = str(cand_row[7] or '')
        candidate_bio = str(cand_row[8] or 'No biography available.')

        # 2. Get the flagged staff member's details + project context
        staff_query = f"""
        SELECT ps.employee_name, ps.role_on_project, ps.seniority_level,
               ps.cost_rate, ps.billing_rate, ps.staffing_margin,
               p.project_name, p.client_name, p.margin_target, p.actual_margin, p.contract_value
        FROM {CATALOG_SCHEMA}.project_staffing_cfo ps
        JOIN {CATALOG_SCHEMA}.projects_cfo p ON ps.project_id = p.project_id
        WHERE ps.staffing_id = {staffing_id}
        """
        staff_resp = workspace_client.statement_execution.execute_statement(
            warehouse_id=warehouse_id, statement=staff_query, wait_timeout="15s"
        )
        staff_row = staff_resp.result.data_array[0] if staff_resp.result and staff_resp.result.data_array else None
        if not staff_row:
            return jsonify({'status': 'fallback', 'message': 'Staff member not found'}), 200

        staff_name = str(staff_row[0] or '')
        staff_role = str(staff_row[1] or '')
        staff_seniority = str(staff_row[2] or '')
        staff_cost = float(staff_row[3] or 0)
        billing_rate = float(staff_row[4] or 0)
        staff_margin = float(staff_row[5] or 0)
        project_name = str(staff_row[6] or '')
        client_name = str(staff_row[7] or '')
        margin_target = float(staff_row[8] or 35)
        actual_margin = float(staff_row[9] or 0)
        contract_value = float(staff_row[10] or 0)

        new_margin = round((billing_rate - candidate_cost) / max(billing_rate, 1) * 100, 1)
        margin_improvement = round(new_margin - staff_margin, 1)

        # 3. Get relevant SOW/RFP document
        doc_query = f"""
        SELECT LEFT(content, 2000) as content_excerpt, title
        FROM {CATALOG_SCHEMA}.documents_cfo
        WHERE reference_id = 'P{project_num:03d}' AND document_type = 'sow'
        LIMIT 1
        """
        doc_resp = workspace_client.statement_execution.execute_statement(
            warehouse_id=warehouse_id, statement=doc_query, wait_timeout="15s"
        )
        doc_row = doc_resp.result.data_array[0] if doc_resp.result and doc_resp.result.data_array else None
        sow_excerpt = str(doc_row[0] or 'No SOW available.') if doc_row else 'No SOW available.'
        sow_title = str(doc_row[1] or f'SOW: {project_name}') if doc_row else f'SOW: {project_name}'

        t_sql_total = _time.time() - t_sql
        logging.info(f"RCC Explain: SQL context gathered in {t_sql_total:.2f}s")

        # 4. Call Opus 4.6 to generate the explanation
        t_llm = _time.time()
        from openai import OpenAI

        # Get token from the workspace client's config (works for both SP and user auth)
        _token = None
        try:
            _token = workspace_client.config.token
        except:
            pass
        if not _token:
            _token = os.environ.get('DATABRICKS_TOKEN', '')
        if not _token:
            try:
                # Last resort: get from SDK headers
                _headers = workspace_client.config.authenticate()
                _token = _headers.get('Authorization', '').replace('Bearer ', '')
            except:
                pass

        if not _token:
            logging.error("RCC Explain: No auth token available for LLM call")
            return jsonify({'status': 'fallback', 'message': 'No auth token for LLM'}), 200

        llm_client = OpenAI(
            api_key=_token,
            base_url=LLM_BASE_URL
        )

        prompt = f"""Generate a concise swap recommendation as a JSON object. Be BRIEF — each reasoning bullet must be exactly 2 sentences. No more.

{{
  "summary": "1-2 punchy sentences on fit and margin impact. Example: 'Priya is a strong fit based on her deep cloud architecture experience and project history that closely mirrors this engagement.'",
  "reasoning": [
    "<strong>Skill Alignment:</strong> Name 2 certifications and state how many of the required skills they match. One sentence on years of relevant experience. MAX 2 sentences total.",
    "<strong>Project History Match:</strong> Cite ONE specific past project — name the client industry, dollar value, duration, and one key outcome metric. MAX 2 sentences total.",
    "<strong>Seniority Optimization:</strong> State the cost rate comparison and margin point improvement in one sentence. State whether this meets or exceeds the target in one sentence. MAX 2 sentences total.",
    "<strong>Cultural Fit:</strong> Name specific colleagues they've worked with OR cite relevant industry experience. MAX 1-2 sentences."
  ]
}}

Return ONLY valid JSON. No markdown fences, no explanation.

CONTEXT:

**Candidate being proposed:** {candidate_name}
- Position: {candidate_position} ({candidate_seniority})
- Cost Rate: ${candidate_cost}/hr
- Skills: {candidate_skills}
- Biography: {candidate_bio}

**Staff member being replaced:** {staff_name}
- Role: {staff_role} ({staff_seniority})
- Cost Rate: ${staff_cost}/hr
- Current Margin: {staff_margin}%

**Project:** {project_name} for {client_name}
- Contract Value: ${contract_value:,.0f}
- Billing Rate: ${billing_rate}/hr per seat
- Margin Target: {margin_target}% | Actual: {actual_margin}%
- New margin if swapped: {new_margin}% (improvement of {margin_improvement} points)

**SOW excerpt:** {sow_excerpt[:800]}

Generate the analysis JSON now."""

        response = llm_client.chat.completions.create(
            messages=[
                {"role": "system", "content": "You generate brief, punchy JSON swap analyses. Each reasoning bullet is MAX 2 sentences. Return valid JSON only — no markdown."},
                {"role": "user", "content": prompt}
            ],
            model=LLM_MODEL_OPUS,
            max_tokens=1024,
            temperature=0.6
        )

        raw = response.choices[0].message.content.strip()
        # Strip code fences if present
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[1] if "\n" in raw else raw[3:]
            if raw.endswith("```"):
                raw = raw[:-3].strip()

        import json as _json
        explanation = _json.loads(raw)

        t_llm_total = _time.time() - t_llm
        logging.info(f"RCC Explain: LLM generated in {t_llm_total:.2f}s")

        # 5. Add source document references
        explanation['candidateName'] = candidate_name
        explanation['sources'] = [
            {"type": "sow", "label": sow_title, "icon": "fa-file-contract"},
            {"type": "resume", "label": f"Employee Profile — {candidate_name}", "icon": "fa-id-badge"},
            {"type": "history", "label": f"Biography — {candidate_name} (LLM-enriched)", "icon": "fa-folder-open"},
            {"type": "performance", "label": f"Staffing Data — {project_name}", "icon": "fa-chart-line"},
        ]

        t_total = _time.time() - t_start
        logging.info(f"RCC Explain: Complete for {candidate_name} → {staff_role} on {project_name} in {t_total:.2f}s")

        return jsonify({
            'status': 'success',
            'data': explanation,
            'source': 'databricks',
            'timing_ms': round(t_total * 1000),
        })

    except Exception as e:
        logging.error(f"RCC Explain: Error — {e}")
        logging.error(traceback.format_exc())
        return jsonify({'status': 'fallback', 'message': str(e)}), 200


def _markdown_to_html(text):
    """Safety net for LLM responses that drift into Markdown despite HTML prompts.

    Python-Markdown's 'extra' extension preserves existing inline HTML, so responses
    already formatted as HTML (agent badges, <strong>, <br>, etc.) pass through
    essentially unchanged. Responses containing Markdown (tables, ##, **bold**, ---)
    get converted to real HTML so the chat bubble renders them correctly.
    """
    if not text:
        return text
    try:
        import markdown as _md
        return _md.markdown(text, extensions=['extra', 'sane_lists', 'nl2br'])
    except Exception as _e:
        logging.warning(f"Markdown post-processing skipped: {_e}")
        return text


@app.route('/api/rcc/chat', methods=['POST'])
def api_rcc_chat():
    """Context-aware AI chat for the RCC staffing advisor drawer."""
    import time as _time
    t_start = _time.time()

    try:
        data = request.get_json() or {}
        user_message = data.get('message', '')
        project_id_str = data.get('project_id', '')
        staff_id = data.get('staff_id', '')
        candidate_id = data.get('candidate_id', '')
        history = data.get('history', [])  # [{role, text}]

        if not user_message:
            return jsonify({'status': 'error', 'message': 'No message provided'}), 400

        logging.info(f"RCC Chat: '{user_message[:80]}' (project={project_id_str}, staff={staff_id}, candidate={candidate_id})")

        from utils import get_workspace_client, get_warehouse_id
        workspace_client = get_workspace_client()
        warehouse_id = get_warehouse_id()

        if not workspace_client or not warehouse_id:
            return jsonify({'status': 'fallback', 'message': 'Databricks not available'}), 200

        # Gather context via targeted SQL queries
        context_parts = []

        # Detect if this is an RFP or a Project
        is_rfp = project_id_str.upper().startswith('RFP') if project_id_str else False

        # RFP context (for pipeline proposals)
        if is_rfp and project_id_str:
            rfp_num = int(project_id_str.replace('RFP', '').replace('rfp', ''))
            logging.info(f"RCC Chat: Loading RFP context for RFP_ID={rfp_num}")

            rfp_query = f"""
            SELECT project_title, client_name, primary_industry, estimated_deal_value,
                   rfp_status, total_positions_required, contractor_positions_required,
                   required_skills, project_region, assigned_partner
            FROM {CATALOG_SCHEMA}.rfp_extract_structured_cfo WHERE RFP_ID = {rfp_num}
            """
            rfp_resp = workspace_client.statement_execution.execute_statement(
                warehouse_id=warehouse_id, statement=rfp_query, wait_timeout="10s"
            )
            if rfp_resp.result and rfp_resp.result.data_array:
                r = rfp_resp.result.data_array[0]
                context_parts.append(f"RFP: {r[0]} for {r[1]} ({r[2]}), deal ${float(r[3] or 0):,.0f}, status: {r[4]}, {r[5]} positions ({r[6]} contractors), skills: {r[7]}, region: {r[8]}, partner: {r[9]}")
            else:
                logging.warning(f"RCC Chat: No RFP data found for RFP_ID={rfp_num}")

            # Get team structure with pre-filled candidates
            team_query = f"""
            SELECT content FROM {CATALOG_SCHEMA}.documents_cfo
            WHERE reference_id = 'TEAM_RFP{rfp_num:03d}' AND document_type = 'team_structure' LIMIT 1
            """
            team_resp = workspace_client.statement_execution.execute_statement(
                warehouse_id=warehouse_id, statement=team_query, wait_timeout="10s"
            )
            if team_resp.result and team_resp.result.data_array:
                import json as _json
                try:
                    team_json = _json.loads(str(team_resp.result.data_array[0][0]))
                    # Format team structure into readable context
                    team_lines = []
                    if 'recommended_model' in team_json:
                        rm = team_json['recommended_model']
                        team_lines.append(f"Recommended Model: projected margin {rm.get('projected_margin')}%, seniority mix: {rm.get('seniority_mix')}, skill coverage: {rm.get('skill_coverage')}%")
                    if 'slots' in team_json:
                        for i, slot in enumerate(team_json['slots']):
                            cand = slot.get('candidate')
                            if cand:
                                team_lines.append(f"  Slot {i+1}: {slot['slot']} — {slot.get('role_title', '')} — FILLED by {cand['name']} (cost ${cand.get('cost_rate', 0)}/hr, margin {cand.get('margin', 0)}%, match {cand.get('match', 'N/A')})")
                            else:
                                team_lines.append(f"  Slot {i+1}: {slot['slot']} — {slot.get('role_title', '')} — EMPTY (needs filling)")
                    context_parts.append(f"CURRENT TEAM STRUCTURE:\n" + "\n".join(team_lines))
                    logging.info(f"RCC Chat: Loaded team structure with {len(team_json.get('slots', []))} slots")
                except Exception as te:
                    context_parts.append(f"TEAM STRUCTURE: {str(team_resp.result.data_array[0][0])[:1500]}")
                    logging.warning(f"RCC Chat: Could not parse team JSON: {te}")
            else:
                logging.warning(f"RCC Chat: No team structure found for TEAM_RFP{rfp_num:03d}")

            # Get RFP document content for additional context
            rfp_doc_query = f"""
            SELECT LEFT(content, 2000) FROM {CATALOG_SCHEMA}.documents_cfo
            WHERE reference_id IN ('PIPELINE_RFP{rfp_num:03d}', 'RFP{rfp_num:03d}')
              AND document_type IN ('pipeline_rfp', 'rfp')
            ORDER BY CASE document_type WHEN 'pipeline_rfp' THEN 1 ELSE 2 END
            LIMIT 1
            """
            doc_resp = workspace_client.statement_execution.execute_statement(
                warehouse_id=warehouse_id, statement=rfp_doc_query, wait_timeout="10s"
            )
            if doc_resp.result and doc_resp.result.data_array:
                context_parts.append(f"RFP DOCUMENT EXCERPT: {str(doc_resp.result.data_array[0][0])[:1500]}")

        # Project context (for sold projects)
        if not is_rfp and project_id_str:
            proj_num = int(project_id_str.replace('P', '').replace('p', ''))
            proj_query = f"""
            SELECT p.project_name, p.client_name, p.contract_value, p.margin_target, p.actual_margin,
                   p.staffed_headcount, p.status, p.required_skills
            FROM {CATALOG_SCHEMA}.projects_cfo p WHERE p.project_id = {proj_num}
            """
            proj_resp = workspace_client.statement_execution.execute_statement(
                warehouse_id=warehouse_id, statement=proj_query, wait_timeout="10s"
            )
            # Staffing details (get actual team first, then use count in project context)
            staff_query = f"""
            SELECT employee_name, role_on_project, seniority_level, cost_rate, billing_rate, staffing_margin, employee_type
            FROM {CATALOG_SCHEMA}.project_staffing_cfo WHERE project_id = {proj_num} AND is_active = TRUE
            ORDER BY staffing_margin ASC
            """
            staff_resp = workspace_client.statement_execution.execute_statement(
                warehouse_id=warehouse_id, statement=staff_query, wait_timeout="10s"
            )
            actual_staff_count = len(staff_resp.result.data_array) if staff_resp.result and staff_resp.result.data_array else 0

            if proj_resp.result and proj_resp.result.data_array:
                r = proj_resp.result.data_array[0]
                context_parts.append(f"PROJECT: {r[0]} for {r[1]}, contract ${float(r[2] or 0):,.0f}, margin target {r[3]}%, actual {r[4]}%, {actual_staff_count} staff on team, skills: {r[7]}")

            if staff_resp.result and staff_resp.result.data_array:
                team_lines = [f"  {r[0]} ({r[2]}, {r[1]}) — cost ${float(r[3] or 0)}/hr, billing ${float(r[4] or 0)}/hr, margin {r[5]}%" for r in staff_resp.result.data_array]
                context_parts.append(f"CURRENT TEAM ({len(team_lines)} members — this is the full roster):\n" + "\n".join(team_lines))

            # Available bench (employees not currently on this project)
            bench_query = f"""
            SELECT full_name, position, seniority_level,
                   CAST(skills AS STRING) as skills_str,
                   cost_rate, billing_rate, utilization_current, region, service_line
            FROM {CATALOG_SCHEMA}.employees_cfo
            WHERE is_available = TRUE
              AND employee_id NOT IN (
                SELECT employee_id FROM {CATALOG_SCHEMA}.project_staffing_cfo
                WHERE project_id = {proj_num} AND is_active = TRUE
              )
            ORDER BY cost_rate ASC
            LIMIT 25
            """
            try:
                bench_resp = workspace_client.statement_execution.execute_statement(
                    warehouse_id=warehouse_id, statement=bench_query, wait_timeout="15s"
                )
                if bench_resp.result and bench_resp.result.data_array:
                    bench_lines = [
                        f"  {r[0]} ({r[2]}, {r[1]}, {r[7]}) — cost ${float(r[4] or 0):,.0f}/hr, bill ${float(r[5] or 0):,.0f}/hr, {float(r[6] or 0):.0f}% utilized, skills: {r[3]}"
                        for r in bench_resp.result.data_array
                    ]
                    context_parts.append(f"AVAILABLE BENCH ({len(bench_lines)} employees not on this project, sorted by cost ascending):\n" + "\n".join(bench_lines))
            except Exception as be:
                logging.warning(f"RCC Chat: Bench query failed — {be}")

        # Candidate biography (if candidate context exists)
        if candidate_id:
            emp_id = int(candidate_id.replace('C', '').replace('c', ''))
            bio_query = f"""
            SELECT e.full_name, e.seniority_level, e.cost_rate, base.biography
            FROM {CATALOG_SCHEMA}.employees_cfo e
            LEFT JOIN {CATALOG_SCHEMA}.employees base ON e.employee_id = base.employee_id
            WHERE e.employee_id = {emp_id}
            """
            bio_resp = workspace_client.statement_execution.execute_statement(
                warehouse_id=warehouse_id, statement=bio_query, wait_timeout="10s"
            )
            if bio_resp.result and bio_resp.result.data_array:
                r = bio_resp.result.data_array[0]
                bio_text = str(r[3] or 'No biography available.')
                context_parts.append(f"CANDIDATE: {r[0]} ({r[1]}, cost ${float(r[2] or 0)}/hr)\nBIOGRAPHY: {bio_text}")

        # Flagged staff member context
        if staff_id:
            sid = int(staff_id.replace('S', '').replace('s', ''))
            flagged_query = f"""
            SELECT employee_name, role_on_project, seniority_level, cost_rate, billing_rate, staffing_margin
            FROM {CATALOG_SCHEMA}.project_staffing_cfo WHERE staffing_id = {sid}
            """
            flagged_resp = workspace_client.statement_execution.execute_statement(
                warehouse_id=warehouse_id, statement=flagged_query, wait_timeout="10s"
            )
            if flagged_resp.result and flagged_resp.result.data_array:
                r = flagged_resp.result.data_array[0]
                context_parts.append(f"STAFF BEING REPLACED: {r[0]} ({r[2]}, {r[1]}) — cost ${float(r[3] or 0)}/hr, margin {r[5]}%")

        t_sql = _time.time() - t_start
        logging.info(f"RCC Chat: Context gathered in {t_sql:.2f}s ({len(context_parts)} sections)")

        # Build conversation for LLM
        context_block = "\n\n".join(context_parts) if context_parts else "No specific project context available."

        # Convert history to OpenAI format (last 6 messages max for context window)
        messages = [
            {"role": "system", "content": f"""You are an AI staffing advisor for a professional services consulting firm. You help managers make informed staffing decisions by analyzing employee profiles, project requirements, and financial data.

You have direct access to:
1. STRUCTURED HR DATA (Genie Space) — the current project team AND the firm's available bench roster (employees not currently on this project), including their skills, seniority, cost rates, billing rates, utilization, region, and service line.
2. UNSTRUCTURED DOCUMENTS (Knowledge Assistant) — employee biographies, project SOWs, RFPs, and past project histories.

You should use the AVAILABLE BENCH data in the context below to answer questions about replacements, candidates, and fit — you do NOT need to ask the user for permission to query or search this data. It is already provided.

CURRENT CONTEXT:
{context_block}

RESPONSE STYLE:
- Be concise: 3-5 short bullet points or 2-3 sentences max
- Start with the relevant agent badge(s) as HTML: <span class="rcc-chat-agent-badge genie"><i class="fas fa-database"></i> Genie Space</span> and/or <span class="rcc-chat-agent-badge ka"><i class="fas fa-file-alt"></i> Knowledge Assistant</span>
- Use <strong> tags for emphasis on key numbers and names
- Use <br> for line breaks, bullet points with •
- When recommending specific people as replacements or candidates, cite their names, cost rate, and skills directly from the AVAILABLE BENCH list in the context
- End with a brief follow-up suggestion
- Reference specific data from the context — names, numbers, percentages
- Do NOT make up data that isn't in the context
- Do NOT ask the user to grant access or permission — use the data you already have"""}
        ]

        # Add recent conversation history
        recent_history = history[-6:] if len(history) > 6 else history
        for msg in recent_history:
            role = 'assistant' if msg.get('role') == 'assistant' else 'user'
            messages.append({"role": role, "content": msg.get('text', '')})

        messages.append({"role": "user", "content": user_message})

        # Call LLM
        t_llm = _time.time()
        from openai import OpenAI
        _token = None
        try:
            _token = workspace_client.config.token
        except:
            pass
        if not _token:
            _token = os.environ.get('DATABRICKS_TOKEN', '')
        if not _token:
            try:
                _headers = workspace_client.config.authenticate()
                _token = _headers.get('Authorization', '').replace('Bearer ', '')
            except:
                pass

        if not _token:
            return jsonify({'status': 'fallback', 'message': 'No auth token'}), 200

        llm_client = OpenAI(
            api_key=_token,
            base_url=LLM_BASE_URL
        )

        response = llm_client.chat.completions.create(
            messages=messages,
            model=LLM_MODEL_OPUS,
            max_tokens=4096,
            temperature=0.7
        )

        reply = response.choices[0].message.content.strip()
        finish_reason = response.choices[0].finish_reason
        if finish_reason == "length":
            logging.warning(f"RCC Chat: Response hit max_tokens — output was truncated ({len(reply)} chars)")
        reply = _markdown_to_html(reply)
        t_total = _time.time() - t_start
        logging.info(f"RCC Chat: Response generated in {t_total:.2f}s (SQL {t_sql:.2f}s, LLM {_time.time()-t_llm:.2f}s, finish={finish_reason})")

        return jsonify({
            'status': 'success',
            'data': {'text': reply},
            'timing_ms': round(t_total * 1000),
        })

    except Exception as e:
        logging.error(f"RCC Chat: Error — {e}")
        logging.error(traceback.format_exc())
        return jsonify({'status': 'fallback', 'message': str(e)}), 200


@app.route('/api/rcc/rfps/<rfp_id>/find-candidates', methods=['POST'])
def api_rcc_find_candidates(rfp_id):
    """Find FTE candidates for an empty RFP team slot via Vector Search."""
    import time as _time
    t_start = _time.time()

    try:
        data = request.get_json() or {}
        required_skills = data.get('required_skills', [])
        slot_seniority = data.get('seniority', 'Consultant')
        slot_hours = data.get('hours', 40)
        exclude_ids = set(data.get('exclude_ids', []))

        skills_text = ' '.join(required_skills) if isinstance(required_skills, list) else str(required_skills)
        logging.info(f"RCC Find: Request for {rfp_id} slot ({slot_seniority}), skills={skills_text[:80]}, excluding {len(exclude_ids)} candidates")

        from utils import get_workspace_client, get_warehouse_id, get_vector_search_client
        from utils.databricks_client import VECTOR_SEARCH_CONFIG
        from utils.talent_matching import calculate_match_grade

        workspace_client = get_workspace_client()
        warehouse_id = get_warehouse_id()
        vs_client = get_vector_search_client()

        if not workspace_client or not warehouse_id or not vs_client:
            logging.error("RCC Find: Databricks or VS client not available")
            return jsonify({'status': 'fallback', 'message': 'Services not available'}), 200

        # Get RFP billing context for margin computation
        rfp_num = int(rfp_id.replace('RFP', '').replace('rfp', ''))
        rfp_query = f"""
        SELECT estimated_deal_value, total_positions_required, project_duration_weeks
        FROM {CATALOG_SCHEMA}.rfp_extract_structured_cfo WHERE RFP_ID = {rfp_num}
        """
        rfp_resp = workspace_client.statement_execution.execute_statement(
            warehouse_id=warehouse_id, statement=rfp_query, wait_timeout="15s"
        )
        rfp_data = rfp_resp.result.data_array[0] if rfp_resp.result and rfp_resp.result.data_array else None
        if rfp_data:
            deal_value = float(rfp_data[0] or 1500000)
            total_pos = int(float(rfp_data[1] or 8))
            duration_wks = int(float(rfp_data[2] or 16))
            implied_billing_rate = deal_value / max(total_pos * duration_wks * 40, 1)
        else:
            implied_billing_rate = 150  # fallback

        # VSI query
        t_vsi = _time.time()
        endpoint_name = VECTOR_SEARCH_CONFIG['endpoint_name']
        employees_index = VECTOR_SEARCH_CONFIG['employees_index']
        employee_index = vs_client.get_index(endpoint_name=endpoint_name, index_name=employees_index)

        search_results = employee_index.similarity_search(
            query_text=skills_text,
            columns=["employee_id", "full_name", "position", "service_line", "region", "skills", "hourly_rate", "profit_margin"],
            num_results=15
        )
        results_data = search_results.get('result', {}).get('data_array', [])
        logging.info(f"RCC Find: VSI → {len(results_data)} results in {_time.time()-t_vsi:.2f}s")

        if not results_data:
            return jsonify({'status': 'fallback', 'message': 'No VSI results'}), 200

        vsi_candidates = []
        similarity_scores = []
        for row in results_data:
            if isinstance(row, (list, tuple)) and len(row) >= 9:
                emp_id = int(float(row[0]))
                score = float(row[8])
                similarity_scores.append(score)
                vsi_candidates.append({
                    'employee_id': emp_id,
                    'full_name': str(row[1] or ''),
                    'skills_raw': str(row[5] or ''),
                    'similarity_score': score,
                })

        # SQL enrich
        t_sql = _time.time()
        emp_ids = [c['employee_id'] for c in vsi_candidates]
        ids_str = ','.join(str(eid) for eid in emp_ids)
        enrich_query = f"""
        SELECT employee_id, seniority_level, cost_rate, is_available, bench_start_date
        FROM {CATALOG_SCHEMA}.employees_cfo WHERE employee_id IN ({ids_str})
        """
        enrich_resp = workspace_client.statement_execution.execute_statement(
            warehouse_id=warehouse_id, statement=enrich_query, wait_timeout="15s"
        )
        enrich_data = enrich_resp.result.data_array if enrich_resp.result and enrich_resp.result.data_array else []
        logging.info(f"RCC Find: Enriched {len(enrich_data)} in {_time.time()-t_sql:.2f}s")

        enrich_map = {}
        for row in enrich_data:
            eid = int(float(row[0]))
            enrich_map[eid] = {
                'seniority_level': str(row[1] or ''),
                'cost_rate': float(row[2] or 0),
                'is_available': str(row[3]).lower() == 'true' if row[3] is not None else False,
                'bench_start_date': str(row[4] or ''),
            }

        # Filter and compute
        slot_rank = SENIORITY_RANK.get(slot_seniority, 3)
        grade_rank_map = {'A+': 9, 'A': 8, 'B+': 7, 'B': 6, 'C+': 5, 'C': 4, 'D+': 3, 'D': 2, 'F': 1}
        filtered = []

        for c in vsi_candidates:
            cid = f"SC{c['employee_id']}"
            if cid in exclude_ids:
                continue
            enriched = enrich_map.get(c['employee_id'])
            if not enriched:
                continue
            # Seniority filter: within ±1 rank of requested slot
            candidate_rank = SENIORITY_RANK.get(enriched['seniority_level'], 0)
            if abs(candidate_rank - slot_rank) > 1:
                continue

            candidate_cost = enriched['cost_rate']
            margin = round((implied_billing_rate - candidate_cost) / max(implied_billing_rate, 1) * 100, 1)
            grade = calculate_match_grade(c['similarity_score'], similarity_scores)

            skills_raw = c['skills_raw']
            try:
                import json as _json
                skills_list = _json.loads(skills_raw) if skills_raw.startswith('[') else [s.strip().strip("'\"") for s in skills_raw.strip("[]").split(",") if s.strip()]
            except:
                skills_list = [s.strip().strip("'\"") for s in skills_raw.strip("[]").split(",") if s.strip()]

            bench_date = enriched['bench_start_date']
            availability = "Available now" if not bench_date or bench_date <= str(__import__('datetime').date.today()) else f"Available {bench_date}"

            filtered.append({
                'id': cid,
                'name': c['full_name'],
                'seniority': enriched['seniority_level'],
                'match': grade,
                'cost_rate': candidate_cost,
                'margin': margin,
                'skills': skills_list,
                'availability': availability,
                '_grade_rank': grade_rank_map.get(grade, 0),
            })

        filtered.sort(key=lambda x: (x['_grade_rank'], x['margin']), reverse=True)
        top_candidates = filtered[:3]
        for c in top_candidates:
            del c['_grade_rank']

        t_total = _time.time() - t_start
        logging.info(f"RCC Find: Returning {len(top_candidates)} candidates for {rfp_id} slot ({slot_seniority}) in {t_total:.2f}s")

        return jsonify({'status': 'success', 'data': top_candidates, 'source': 'databricks', 'timing_ms': round(t_total * 1000)})

    except Exception as e:
        logging.error(f"RCC Find: Error — {e}")
        logging.error(traceback.format_exc())
        return jsonify({'status': 'fallback', 'message': str(e)}), 200


@app.route('/api/rcc/rfps/<rfp_id>/document')
def api_rcc_rfp_document(rfp_id):
    """Fetch the full RFP document from documents_cfo for the 'View Full RFP' modal."""
    try:
        from utils import get_workspace_client, get_warehouse_id
        workspace_client = get_workspace_client()
        warehouse_id = get_warehouse_id()
        if not workspace_client or not warehouse_id:
            return jsonify({'status': 'fallback', 'message': 'Databricks not available'}), 200

        rfp_num = int(rfp_id.replace('RFP', '').replace('rfp', ''))
        rfp_ref = f"RFP{rfp_num:03d}"

        # Try pipeline_rfp first (detailed), fall back to base rfp
        doc_query = f"""
        SELECT d.content, d.title, r.client_name, r.project_title
        FROM {CATALOG_SCHEMA}.documents_cfo d
        JOIN {CATALOG_SCHEMA}.rfp_extract_structured_cfo r ON r.RFP_ID = {rfp_num}
        WHERE d.reference_id IN ('PIPELINE_{rfp_ref}', '{rfp_ref}')
          AND d.document_type IN ('pipeline_rfp', 'rfp')
        ORDER BY CASE d.document_type WHEN 'pipeline_rfp' THEN 1 ELSE 2 END
        LIMIT 1
        """
        resp = workspace_client.statement_execution.execute_statement(
            warehouse_id=warehouse_id, statement=doc_query, wait_timeout="15s"
        )
        doc_data = resp.result.data_array[0] if resp.result and resp.result.data_array else None

        if not doc_data:
            logging.warning(f"RCC Doc: No document found for {rfp_ref}")
            return jsonify({'status': 'fallback', 'message': 'Document not found'}), 200

        content = str(doc_data[0] or '')
        title = str(doc_data[3] or doc_data[1] or '')
        client = str(doc_data[2] or '')

        logging.info(f"RCC Doc: Loaded document for {rfp_ref} ({len(content)} chars)")

        return jsonify({
            'status': 'success',
            'data': {
                'title': title,
                'client': client,
                'rfp_number': f"RFP-2026-{rfp_num:03d}",
                'content': content,
            }
        })

    except Exception as e:
        logging.error(f"RCC Doc: Error — {e}")
        return jsonify({'status': 'fallback', 'message': str(e)}), 200


@app.route('/api/rcc/rfps/<rfp_id>/team-structure')
def api_rcc_rfp_team_structure(rfp_id):
    """Fetch the pre-generated team structure JSON for an RFP."""
    try:
        from utils import get_workspace_client, get_warehouse_id
        workspace_client = get_workspace_client()
        warehouse_id = get_warehouse_id()
        if not workspace_client or not warehouse_id:
            return jsonify({'status': 'fallback', 'message': 'Databricks not available'}), 200

        rfp_num = int(rfp_id.replace('RFP', '').replace('rfp', ''))
        team_ref = f"TEAM_RFP{rfp_num:03d}"

        query = f"""
        SELECT content FROM {CATALOG_SCHEMA}.documents_cfo
        WHERE reference_id = '{team_ref}' AND document_type = 'team_structure'
        LIMIT 1
        """
        resp = workspace_client.statement_execution.execute_statement(
            warehouse_id=warehouse_id, statement=query, wait_timeout="15s"
        )
        data = resp.result.data_array[0] if resp.result and resp.result.data_array else None

        if not data:
            logging.warning(f"RCC Team: No team structure found for {team_ref}")
            return jsonify({'status': 'fallback', 'message': 'Team structure not found'}), 200

        import json as _json
        team_data = _json.loads(str(data[0]))
        logging.info(f"RCC Team: Loaded team structure for {team_ref} ({len(team_data.get('slots', []))} slots)")

        return jsonify({'status': 'success', 'data': team_data, 'source': 'databricks'})

    except Exception as e:
        logging.error(f"RCC Team: Error — {e}")
        return jsonify({'status': 'fallback', 'message': str(e)}), 200


@app.route('/api/rfps')
def api_rfps():
    """Get list of available RFPs from Databricks"""
    try:
        if UTILS_AVAILABLE:
            success, rfp_data, error_msg = get_rfp_list()
            
            if success:
                return jsonify({
                    'status': 'success',
                    'data': rfp_data,
                    'count': len(rfp_data)
                })
            else:
                logging.warning(f"RFP loading failed: {error_msg}")
        
        # Return mock data if utils unavailable or Databricks fails
        mock_rfps = [
            {
                'RFP_ID': 1,
                'client_name': 'Aurora Retail Inc.',
                'project_title': 'Digital Transformation Strategy',
                'primary_industry': 'Retail'
            },
            {
                'RFP_ID': 2,
                'client_name': 'TechCorp Solutions',
                'project_title': 'Cloud Migration Project',
                'primary_industry': 'Technology'
            }
        ]
        return jsonify({
            'status': 'success',
            'data': mock_rfps,
            'count': len(mock_rfps),
            'note': 'Using mock data'
        })
            
    except Exception as e:
        logging.error(f"Error in /api/rfps: {e}")
        return jsonify({
            'status': 'error',
            'message': 'Failed to load RFPs',
            'details': str(e)
        }), 500

@app.route('/api/search', methods=['POST'])
def api_search():
    """Perform talent matching search using real Databricks vector search"""
    try:
        data = request.get_json()
        rfp_id = data.get('rfp_id')
        num_candidates = data.get('num_candidates', 10)

        project_budget = data.get('project_budget')
        project_duration = data.get('project_duration')
        target_margin = data.get('target_margin')
        optimization_mode = data.get('optimization_mode', 'balanced')

        if not rfp_id:
            return jsonify({
                'status': 'error',
                'message': 'RFP ID is required'
            }), 400

        logging.info(f"🔍 Searching for talent matches - RFP ID: {rfp_id}, Candidates: {num_candidates}, Mode: {optimization_mode}")

        success, results, project_info, error_msg = find_talent_matches(
            rfp_id=int(rfp_id),
            num_candidates=int(num_candidates),
            project_budget=float(project_budget) if project_budget else None,
            project_duration=int(project_duration) if project_duration else None,
            target_margin=float(target_margin) if target_margin else None,
            optimization_mode=optimization_mode
        )
        
        if success:
            # Format skills for display
            for result in results:
                result['skills'] = format_skills_for_display(result.get('skills', []))
            
            logging.info(f"✅ Search successful - Found {len(results)} candidates")
            return jsonify({
                'status': 'success',
                'data': results,
                'count': len(results),
                'rfp_id': rfp_id,
                'project_info': project_info,
                'search_params': {
                    'num_candidates': num_candidates,
                    'project_budget': project_budget,
                    'project_duration': project_duration,
                    'target_margin': target_margin,
                    'optimization_mode': optimization_mode
                }
            })
        else:
            # Return mock data if search fails
            logging.warning(f"Search failed: {error_msg}")
            mock_results = [
                {
                    'match_grade': 'A+',
                    'raw_score': 0.0033238363,
                    'employee_id': 75,
                    'full_name': 'Frank Borg',
                    'position': 'Senior Associate',
                    'service_line': 'Digital Transformation',
                    'region': 'EMEA',
                    'skills': ['Artificial Intelligence', 'Data Engineering', 'SQL']
                },
                {
                    'match_grade': 'A',
                    'raw_score': 0.0032142503,
                    'employee_id': 142,
                    'full_name': 'Sarah Chen',
                    'position': 'Manager',
                    'service_line': 'Cloud Computing',
                    'region': 'AMER',
                    'skills': ['Cloud Architecture', 'DevOps', 'Python']
                }
            ]
            
            return jsonify({
                'status': 'success',
                'data': mock_results,
                'count': len(mock_results),
                'rfp_id': rfp_id,
                'project_info': project_info,
                'note': 'Using mock data - Vector search unavailable',
                'error_details': error_msg
            })
        
    except Exception as e:
        logging.error(f"Error in /api/search: {e}")
        logging.error(traceback.format_exc())
        return jsonify({
            'status': 'error',
            'message': 'Search failed',
            'details': str(e)
        }), 500

@app.route('/api/project-details/<int:rfp_id>')
def api_project_details(rfp_id):
    """Get detailed information for a specific RFP"""
    try:
        success, project_data, error_msg = get_project_details(rfp_id)
        
        if success:
            return jsonify({
                'status': 'success',
                'data': project_data
            })
        else:
            # Return mock data if unavailable
            logging.warning(f"Project details loading failed: {error_msg}")
            mock_project = {
                'rfp_id': rfp_id,
                'client_name': 'Aurora Retail Inc.',
                'project_title': 'Digital Transformation Strategy for Omni-Channel Retail',
                'primary_industry': 'Retail',
                'required_skills': ['AI', 'Machine Learning', 'Data Analytics', 'NLP'],
                'duration_weeks': 24,
                'estimated_budget': 750000,
                'margin_target': 0.25,
                'team_size_estimate': 8
            }
            
            return jsonify({
                'status': 'success',
                'data': mock_project,
                'note': 'Using mock data - Databricks connection unavailable'
            })
            
    except Exception as e:
        logging.error(f"Error in /api/project-details: {e}")
        return jsonify({
            'status': 'error',
            'message': 'Failed to load project details',
            'details': str(e)
        }), 500

@app.route('/api/export', methods=['POST'])
def api_export():
    """Export search results in various formats"""
    try:
        data = request.get_json()
        format_type = data.get('format', 'csv')  # csv, json, txt
        results = data.get('results', [])

        if not results:
            return jsonify({
                'status': 'error',
                'message': 'No results to export'
            }), 400

        # Process export (this could be enhanced to generate actual files)
        return jsonify({
            'status': 'success',
            'message': f'Export in {format_type} format ready',
            'count': len(results)
        })

    except Exception as e:
        logging.error(f"Error in /api/export: {e}")
        return jsonify({
            'status': 'error',
            'message': 'Export failed',
            'details': str(e)
        }), 500

@app.route('/api/generate-rfp-response', methods=['POST'])
def generate_rfp_response():
    """Generate an RFP response PDF with the proposed team."""
    try:
        from utils.rfp_pdf_service import generate_rfp_response_pdf, RFPResponseData, TeamMember

        data = request.get_json()
        if not data:
            return jsonify({'status': 'error', 'message': 'No data provided'}), 400

        # Build team members from request
        team_members = []
        for member in data.get('team_members', []):
            team_members.append(TeamMember(
                name=member.get('name', 'TBD'),
                role_title=member.get('role_title', ''),
                level=member.get('level', ''),
                hours_per_week=member.get('hours_per_week', 40),
                cost_rate=member.get('cost_rate', 0),
                skills=member.get('skills', []),
                is_contractor=member.get('is_contractor', False),
                firm=member.get('firm', ''),
            ))

        rfp_data = RFPResponseData(
            rfp_id=data.get('rfp_id', ''),
            project_title=data.get('project_title', ''),
            client_name=data.get('client_name', ''),
            rfp_number=data.get('rfp_number', ''),
            deal_value=float(data.get('deal_value', 0)),
            duration_weeks=int(data.get('duration_weeks', 16)),
            partner_name=data.get('partner_name', ''),
            required_skills=data.get('required_skills', []),
            team_members=team_members,
            projected_margin=float(data.get('projected_margin', 0)),
            weekly_cost=float(data.get('weekly_cost', 0)),
            executive_summary=data.get('executive_summary', ''),
            scope_of_work=data.get('scope_of_work', ''),
            timeline=data.get('timeline', ''),
        )

        pdf_bytes = generate_rfp_response_pdf(rfp_data)

        safe_title = rfp_data.project_title.replace(' ', '_').replace('/', '-')[:40]
        filename = f"RFP_Response_{rfp_data.rfp_id}_{safe_title}.pdf"

        return Response(
            pdf_bytes,
            mimetype='application/pdf',
            headers={
                'Content-Disposition': f'attachment; filename="{filename}"',
                'Content-Length': str(len(pdf_bytes)),
            }
        )

    except Exception as e:
        logging.error(f"Error generating RFP response PDF: {e}")
        logging.error(traceback.format_exc())
        return jsonify({
            'status': 'error',
            'message': 'PDF generation failed',
            'details': str(e)
        }), 500


@app.route('/api/generate-staffing-change-pdf', methods=['POST'])
def generate_staffing_change_pdf():
    """Generate a Staffing Change Summary PDF after resource swaps."""
    try:
        from utils.rfp_pdf_service import generate_staffing_change_pdf as gen_pdf, StaffingChangeData, SwapDetail

        data = request.get_json()
        if not data:
            return jsonify({'status': 'error', 'message': 'No data provided'}), 400

        swaps = []
        for s in data.get('swaps', []):
            swaps.append(SwapDetail(
                original_name=s.get('original_name', ''),
                original_role=s.get('original_role', ''),
                original_seniority=s.get('original_seniority', ''),
                original_margin=float(s.get('original_margin', 0)),
                new_name=s.get('new_name', ''),
                new_seniority=s.get('new_seniority', ''),
                new_margin=float(s.get('new_margin', 0)),
                margin_improvement=float(s.get('new_margin', 0)) - float(s.get('original_margin', 0)),
            ))

        change_data = StaffingChangeData(
            project_name=data.get('project_name', ''),
            client_name=data.get('client_name', ''),
            partner_name=data.get('partner_name', ''),
            contract_value=float(data.get('contract_value', 0)),
            original_margin=float(data.get('original_margin', 0)),
            projected_margin=float(data.get('projected_margin', 0)),
            margin_target=float(data.get('margin_target', 35)),
            swap_count=len(swaps),
            swaps=swaps,
        )

        pdf_bytes = gen_pdf(change_data)

        safe_name = change_data.project_name.replace(' ', '_').replace('/', '-')[:40]
        filename = f"Staffing_Change_Summary_{safe_name}.pdf"

        return Response(
            pdf_bytes,
            mimetype='application/pdf',
            headers={
                'Content-Disposition': f'attachment; filename="{filename}"',
                'Content-Length': str(len(pdf_bytes)),
            }
        )

    except Exception as e:
        logging.error(f"Error generating staffing change PDF: {e}")
        logging.error(traceback.format_exc())
        return jsonify({
            'status': 'error',
            'message': 'PDF generation failed',
            'details': str(e)
        }), 500


@app.route('/api/reservation/<int:reservation_id>', methods=['GET'])
def api_get_reservation(reservation_id):
    """Get employees for a specific reservation ID"""
    try:
        from utils import get_workspace_client, get_warehouse_id

        workspace_client = get_workspace_client()
        warehouse_id = get_warehouse_id()

        if not workspace_client or not warehouse_id:
            return jsonify({
                'status': 'error',
                'message': 'Databricks connection not available'
            }), 500

        query = f"""
            SELECT
                er.employee_id,
                er.full_name,
                er.position,
                er.service_line,
                er.region,
                er.hourly_rate,
                er.profit_margin,
                er.skills
            FROM {CATALOG_SCHEMA}.employees_reserved er
            WHERE er.reservation_id = {reservation_id}
            ORDER BY er.full_name
        """

        response = workspace_client.statement_execution.execute_statement(
            warehouse_id=warehouse_id,
            statement=query,
            wait_timeout='30s'
        )

        if response.status and response.status.state == 'SUCCEEDED':
            employees = []
            if response.result and response.result.data_array:
                for row in response.result.data_array:
                    employees.append({
                        'employee_id': row[0],
                        'full_name': row[1],
                        'position': row[2],
                        'service_line': row[3],
                        'region': row[4],
                        'hourly_rate': row[5],
                        'profit_margin': row[6],
                        'skills': row[7] if len(row) > 7 else []
                    })

            return jsonify({
                'status': 'success',
                'reservation_id': reservation_id,
                'count': len(employees),
                'employees': employees
            })
        else:
            return jsonify({
                'status': 'error',
                'message': f'Query failed: {response.status}'
            }), 500

    except Exception as e:
        logging.error(f"Error getting reservation {reservation_id}: {e}")
        logging.error(traceback.format_exc())
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/reserve-team', methods=['POST'])
def api_reserve_team():
    """Reserve team resources by writing to Databricks table"""
    try:
        data = request.get_json()
        team_members = data.get('team_members', [])

        if not team_members:
            return jsonify({
                'status': 'error',
                'message': 'No team members provided'
            }), 400

        from utils import get_workspace_client, get_warehouse_id

        workspace_client = get_workspace_client()
        warehouse_id = get_warehouse_id()

        if not workspace_client or not warehouse_id:
            return jsonify({
                'status': 'error',
                'message': 'Databricks connection not available'
            }), 500

        # Log team members data for debugging
        logging.info(f"Received {len(team_members)} team members to reserve")
        logging.info(f"First member data: {team_members[0] if team_members else 'None'}")

        # Get max reservation_id
        max_id_query = f"""
            SELECT COALESCE(MAX(reservation_id), 0) as max_id
            FROM {CATALOG_SCHEMA}.employees_reserved
        """

        logging.info(f"Executing query: {max_id_query}")
        max_id_response = workspace_client.statement_execution.execute_statement(
            warehouse_id=warehouse_id,
            statement=max_id_query,
            wait_timeout="30s"
        )

        # Get the new reservation_id
        new_reservation_id = 1
        if max_id_response.result and max_id_response.result.data_array:
            current_max = max_id_response.result.data_array[0][0]
            # Convert to int to handle string or int return types
            current_max_int = int(current_max) if current_max else 0
            new_reservation_id = current_max_int + 1

        logging.info(f"New reservation_id will be: {new_reservation_id}")

        # Prepare insert statements
        for member in team_members:
            # Parse skills array
            skills = member.get('skills', [])
            if isinstance(skills, str):
                try:
                    import json
                    skills = json.loads(skills)
                except:
                    skills = [s.strip() for s in skills.split(',')]

            # Escape single quotes in strings
            def escape_sql_string(s):
                if s is None:
                    return ''
                return str(s).replace("'", "''")

            # Format skills array for SQL with proper escaping
            skills_formatted = ", ".join([f"'{escape_sql_string(skill)}'" for skill in skills])

            insert_query = f"""
                INSERT INTO {CATALOG_SCHEMA}.employees_reserved
                (reservation_id, employee_id, full_name, position, service_line, region, skills, hourly_rate, profit_margin)
                VALUES (
                    {new_reservation_id},
                    {member.get('employee_id')},
                    '{escape_sql_string(member.get('full_name'))}',
                    '{escape_sql_string(member.get('position'))}',
                    '{escape_sql_string(member.get('service_line'))}',
                    '{escape_sql_string(member.get('region'))}',
                    array({skills_formatted}),
                    {member.get('hourly_rate', 0)},
                    {member.get('profit_margin', 0)}
                )
            """

            logging.info(f"Executing insert query for employee {member.get('employee_id')}: {insert_query[:200]}...")

            result = workspace_client.statement_execution.execute_statement(
                warehouse_id=warehouse_id,
                statement=insert_query,
                wait_timeout="30s"
            )

            logging.info(f"Insert result status: {result.status}")

        # Verify the inserts by counting records with the new reservation_id
        verify_query = f"""
            SELECT COUNT(*) as count
            FROM {CATALOG_SCHEMA}.employees_reserved
            WHERE reservation_id = {new_reservation_id}
        """

        verify_response = workspace_client.statement_execution.execute_statement(
            warehouse_id=warehouse_id,
            statement=verify_query,
            wait_timeout="30s"
        )

        inserted_count = 0
        if verify_response.result and verify_response.result.data_array:
            inserted_count = int(verify_response.result.data_array[0][0])

        logging.info(f"✅ Successfully reserved {len(team_members)} resources with reservation_id {new_reservation_id}")
        logging.info(f"Verification: {inserted_count} records found with reservation_id {new_reservation_id}")

        if inserted_count != len(team_members):
            logging.warning(f"Mismatch: Expected {len(team_members)} records but found {inserted_count}")

        return jsonify({
            'status': 'success',
            'reservation_id': new_reservation_id,
            'count': len(team_members),
            'inserted_count': inserted_count,
            'message': f'Successfully reserved {len(team_members)} resources'
        })

    except Exception as e:
        logging.error(f"Error in /api/reserve-team: {e}")
        logging.error(traceback.format_exc())
        return jsonify({
            'status': 'error',
            'message': 'Reservation failed',
            'details': str(e)
        }), 500

def _format_query_result(result_data):
    """Helper function to format Genie query results into readable text"""
    try:
        # Check for data array
        if hasattr(result_data, 'data_array') and result_data.data_array:
            data_array = result_data.data_array

            # Get column names if available
            columns = []
            if hasattr(result_data, 'schema') and result_data.schema:
                if hasattr(result_data.schema, 'columns'):
                    columns = [col.name if hasattr(col, 'name') else str(col) for col in result_data.schema.columns]

            # Format the response
            if len(data_array) == 0:
                return "No results found."

            # Single value result
            if len(data_array) == 1 and len(data_array[0]) == 1:
                value = data_array[0][0]
                col_name = columns[0] if columns else "Result"
                return f"{col_name}: {value}"

            # Multiple rows - format as list
            response_parts = []
            for i, row in enumerate(data_array[:10]):  # Limit to 10 rows
                if columns and len(columns) > 0:
                    row_text = ", ".join([f"{columns[j]}: {row[j]}" for j in range(min(len(row), len(columns)))])
                else:
                    row_text = ", ".join([str(val) for val in row])
                response_parts.append(f"{i+1}. {row_text}")

            if len(data_array) > 10:
                response_parts.append(f"\n... and {len(data_array) - 10} more results")

            return "\n".join(response_parts)

        # Fallback
        return str(result_data)

    except Exception as e:
        logging.error(f"Error formatting query result: {e}")
        return "I found some results but had trouble formatting them."

@app.route('/api/genie/start-conversation', methods=['POST'])
def api_genie_start():
    """Start a new Genie conversation"""
    try:
        data = request.get_json()
        question = data.get('question', '')

        if not question:
            return jsonify({
                'status': 'error',
                'message': 'Question is required'
            }), 400

        from utils import get_workspace_client
        workspace_client = get_workspace_client()

        if not workspace_client:
            return jsonify({
                'status': 'error',
                'message': 'Databricks connection not available'
            }), 500

        # Get Genie space ID from environment
        genie_space_id = get_genie_space_id()
        if not genie_space_id:
            return jsonify({
                'status': 'error',
                'message': 'Genie space not configured'
            }), 500

        # Start conversation with Genie
        response = workspace_client.genie.start_conversation(
            space_id=genie_space_id,
            content=question
        )

        logging.info(f"Started Genie conversation: {response.conversation_id}")

        return jsonify({
            'status': 'success',
            'conversation_id': response.conversation_id,
            'message_id': response.message_id
        })

    except Exception as e:
        logging.error(f"Error starting Genie conversation: {e}")
        logging.error(traceback.format_exc())
        return jsonify({
            'status': 'error',
            'message': 'Failed to start conversation',
            'details': str(e)
        }), 500

@app.route('/api/genie/message-status/<conversation_id>/<message_id>', methods=['GET'])
def api_genie_status(conversation_id, message_id):
    """Check Genie message status and get response"""
    try:
        from utils import get_workspace_client
        workspace_client = get_workspace_client()

        genie_space_id = get_genie_space_id()

        # Get message status
        message = workspace_client.genie.get_message(
            space_id=genie_space_id,
            conversation_id=conversation_id,
            message_id=message_id
        )

        status_value = message.status.value if message.status else 'UNKNOWN'

        result = {
            'status': 'success',
            'message_status': status_value,
            'content': None
        }

        # If completed, extract the response
        if message.status and message.status.value == 'COMPLETED':
            if message.attachments and len(message.attachments) > 0:
                content_found = False

                for attachment in message.attachments:
                    # Priority 1: Text response (direct answer)
                    if hasattr(attachment, 'text') and attachment.text:
                        text_content = None
                        if hasattr(attachment.text, 'content'):
                            text_content = attachment.text.content
                        elif isinstance(attachment.text, str):
                            text_content = attachment.text

                        if text_content:
                            result['content'] = text_content
                            logging.info(f"Genie text response: {text_content[:100]}...")
                            content_found = True
                            break

                # No query result fetching needed - auto-retry handles this

                if not content_found:
                    logging.warning(f"No extractable content in attachments for message {message_id}")
                    if message.attachments:
                        logging.warning(f"First attachment type: {type(message.attachments[0])}")
                        first_att = message.attachments[0]
                        logging.warning(f"Has text: {hasattr(first_att, 'text')}, Has query: {hasattr(first_att, 'query')}")
                        if hasattr(first_att, 'text'):
                            logging.warning(f"Text object: {first_att.text}")
                        if hasattr(first_att, 'query'):
                            logging.warning(f"Query object: {first_att.query}")
                    result['content'] = "I processed your question but couldn't extract a clear answer. Please try rephrasing your question."
            else:
                logging.warning(f"No attachments found for completed message {message_id}")
                result['content'] = "I completed processing but didn't generate a response. Please try rephrasing your question."
        elif message.status and message.status.value == 'FAILED':
            error_msg = message.error.message if hasattr(message, 'error') and message.error else 'Unknown error'
            logging.error(f"Genie message failed: {error_msg}")
            result['content'] = f"I encountered an error: {error_msg}"

        return jsonify(result)

    except Exception as e:
        logging.error(f"Error getting Genie message status: {e}")
        logging.error(traceback.format_exc())
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/genie/send-message', methods=['POST'])
def api_genie_send():
    """Send follow-up message in existing conversation"""
    try:
        data = request.get_json()
        conversation_id = data.get('conversation_id')
        question = data.get('question', '')

        if not conversation_id or not question:
            return jsonify({
                'status': 'error',
                'message': 'Conversation ID and question are required'
            }), 400

        from utils import get_workspace_client
        workspace_client = get_workspace_client()

        genie_space_id = get_genie_space_id()

        # Send follow-up message
        response = workspace_client.genie.create_message(
            space_id=genie_space_id,
            conversation_id=conversation_id,
            content=question
        )

        # The response object has message_id as an attribute, not id
        message_id = None
        if hasattr(response, 'message_id'):
            message_id = response.message_id
        elif hasattr(response, 'id'):
            message_id = response.id
        else:
            logging.error(f"Response object: {response}")
            logging.error(f"Response attributes: {dir(response)}")
            raise Exception("Could not extract message_id from response")

        logging.info(f"Created follow-up message: {message_id}")

        return jsonify({
            'status': 'success',
            'message_id': message_id
        })

    except Exception as e:
        logging.error(f"Error sending Genie message: {e}")
        logging.error(traceback.format_exc())
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/dashboard-token')
def api_dashboard_token():
    """Generate Databricks dashboard embedding token using OAuth"""
    try:
        import requests
        import base64

        # Get credentials from environment
        client_id = os.environ.get('CLIENT_ID') or os.environ.get('DATABRICKS_CLIENT_ID')
        client_secret = os.environ.get('CLIENT_SECRET') or os.environ.get('DATABRICKS_CLIENT_SECRET')
        host = os.environ.get('DATABRICKS_HOST', '')

        # Ensure host has https:// scheme
        if not host.startswith('http'):
            host = f'https://{host}'

        if not client_id or not client_secret:
            logging.error("Missing CLIENT_ID or CLIENT_SECRET for OAuth")
            return jsonify({
                'status': 'error',
                'message': 'Service principal credentials not configured'
            }), 500

        # Step 1: Get the required scopes from the dashboard
        dashboard_id = DASHBOARD_ID

        # Create basic auth header
        basic_auth = base64.b64encode(f"{client_id}:{client_secret}".encode()).decode()

        # First, get token info to know what scopes we need
        token_info_url = f"{host}/api/2.0/lakeview/dashboards/{dashboard_id}/tokeninfo"

        try:
            token_info_response = requests.get(
                token_info_url,
                headers={"Authorization": f"Basic {basic_auth}"}
            )
            token_info_response.raise_for_status()
            token_info = token_info_response.json()
            scopes = token_info.get('scopes', 'all-apis')
        except Exception as e:
            logging.warning(f"Could not get token info, using default scopes: {e}")
            scopes = 'all-apis'

        # Step 2: Mint the OAuth token with proper scopes
        token_url = f"{host}/oidc/v1/token"

        token_response = requests.post(
            token_url,
            data={
                'grant_type': 'client_credentials',
                'scope': scopes
            },
            headers={
                'Authorization': f'Basic {basic_auth}'
            }
        )

        token_response.raise_for_status()
        token_data = token_response.json()

        access_token = token_data.get('access_token')

        if not access_token:
            raise Exception("No access_token in response")

        logging.info(f"✅ Successfully generated OAuth token with scopes: {scopes}")

        return jsonify({
            'status': 'success',
            'token': access_token
        })

    except requests.exceptions.HTTPError as e:
        logging.error(f"HTTP error generating dashboard token: {e}")
        logging.error(f"Response: {e.response.text if hasattr(e, 'response') else 'No response'}")
        logging.error(traceback.format_exc())

        return jsonify({
            'status': 'error',
            'message': 'Failed to generate dashboard token',
            'details': str(e)
        }), 500

    except Exception as e:
        logging.error(f"Error generating dashboard token: {e}")
        logging.error(traceback.format_exc())

        return jsonify({
            'status': 'error',
            'message': 'Failed to generate dashboard token',
            'details': str(e)
        }), 500

# ===========================
# ERROR HANDLERS
# ===========================

@app.errorhandler(404)
def not_found_error(error):
    return render_template('errors/404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('errors/500.html'), 500

# ===========================
# DEVELOPMENT HELPERS
# ===========================

@app.route('/api/debug/databricks')
def debug_databricks():
    """Debug endpoint to check Databricks connection status"""
    if app.debug:
        connection_status = test_databricks_connection()
        return jsonify(connection_status)
    else:
        return jsonify({'error': 'Debug mode only'}), 403

# ===========================
# MAIN APPLICATION
# ===========================

if __name__ == '__main__':
    # Initialize Databricks before starting the app
    logging.info("🚀 Starting Billable Brilliance application...")
    
    # Try to initialize Databricks
    success = initialize_databricks()
    if success:
        logging.info("✅ Databricks initialization successful")
    else:
        logging.warning("⚠️  Databricks initialization failed - running with mock data")
    
    # Start the Flask app
    app.run(debug=True, host='0.0.0.0', port=8000)

# ===========================
# DEPLOYMENT NOTES
# ===========================
"""
For Databricks Apps deployment:

1. Ensure these environment variables are set:
   - DATABRICKS_HOST
   - CLIENT_ID (or DATABRICKS_CLIENT_ID)
   - CLIENT_SECRET (or DATABRICKS_CLIENT_SECRET)
   - DATABRICKS_WAREHOUSE_ID

2. Make sure the following Databricks resources exist (created by the
   data-generation job in this bundle):
   - Vector search endpoint: ${VS_ENDPOINT}
   - Employee index: ${DATABRICKS_CATALOG}.${DATABRICKS_SCHEMA}.employees_vsi
   - Documents index: ${DATABRICKS_CATALOG}.${DATABRICKS_SCHEMA}.documents_vsi
   - SQL tables in ${DATABRICKS_CATALOG}.${DATABRICKS_SCHEMA}

3. Grant necessary permissions to the app's service principal:
   - CAN_USE on SQL warehouse
   - SELECT on source tables
   - Vector search access

4. File structure should be:
   your-flask-app/
   ├── app.py
   ├── app.yaml
   ├── requirements.txt
   ├── utils/
   │   ├── __init__.py
   │   ├── databricks_client.py
   │   └── talent_matching.py
   ├── static/
   └── templates/
"""