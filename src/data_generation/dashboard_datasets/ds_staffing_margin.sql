-- Dataset: Staffing Margin by Resource
-- Powers: Project staffing table showing per-seat margins, senior-heavy detection
-- Used for both the dashboard and the resource management page drill-down

SELECT
  p.project_id,
  p.project_name,
  p.client_name,
  p.partner_name,
  p.region,
  p.contract_value,
  p.margin_target,
  p.actual_margin,
  s.staffing_id,
  s.employee_id,
  s.employee_name,
  s.role_on_project,
  s.seniority_level,
  s.hours_per_week,
  s.billing_rate,
  s.cost_rate,
  s.staffing_margin
FROM financial_services.billable_brilliance.project_staffing_cfo s
JOIN financial_services.billable_brilliance.projects_cfo p
  ON s.project_id = p.project_id
WHERE s.is_active = TRUE
  AND p.status = 'Active'
ORDER BY p.partner_name, p.project_name, s.staffing_margin ASC
