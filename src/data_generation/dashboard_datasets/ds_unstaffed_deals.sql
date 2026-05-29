-- Dataset: Top Unstaffed Deals
-- Powers: Workflow table showing RFPs that need staffing action
-- Columns: Project Title, Client, Start Date, Duration, Total Reqs, Contractor Reqs

SELECT
  RFP_ID,
  project_title,
  client_name,
  project_start_date,
  project_duration_weeks,
  total_positions_required,
  contractor_positions_required,
  rfp_status,
  assigned_partner,
  received_date,
  DATEDIFF(CURRENT_DATE(), received_date) AS days_since_received,
  estimated_deal_value
FROM financial_services.billable_brilliance.rfp_extract_structured_cfo
WHERE rfp_status IN ('New', 'In Review')
ORDER BY days_since_received DESC
