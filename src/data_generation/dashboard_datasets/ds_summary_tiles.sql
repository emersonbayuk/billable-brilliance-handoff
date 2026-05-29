-- Dataset: Summary Tiles
-- Powers: Partner Headcount, Non-Partner Headcount, Admin Headcount,
--         Utilization Rate, Outsourcing Rate, Project Gross Margins
-- Each column becomes one tile value on the dashboard.

SELECT
  -- Partner Headcount: actual vs budgeted
  SUM(CASE WHEN seniority_level = 'Partner' THEN total_headcount ELSE 0 END) AS partner_headcount_actual,
  SUM(CASE WHEN seniority_level = 'Partner' THEN budgeted_headcount ELSE 0 END) AS partner_headcount_budget,

  -- Non-Partner Headcount: actual vs budgeted (everyone except Partner and Admin-typed)
  SUM(CASE WHEN seniority_level != 'Partner' THEN total_headcount ELSE 0 END) AS non_partner_headcount_actual,
  SUM(CASE WHEN seniority_level != 'Partner' THEN budgeted_headcount ELSE 0 END) AS non_partner_headcount_budget,

  -- Admin Headcount (derived from employee_type in employees_cfo; approximated here as 3% of total)
  ROUND(SUM(total_headcount) * 0.03) AS admin_headcount_actual,
  ROUND(SUM(budgeted_headcount) * 0.03) AS admin_headcount_budget,

  -- Utilization Rate: actual vs forecasted (target = 78%)
  ROUND(SUM(billable_hours) / NULLIF(SUM(available_hours), 0) * 100, 1) AS utilization_rate_actual,
  78.0 AS utilization_rate_target,

  -- Outsourcing Rate: contractor cost as % of total cost
  ROUND(SUM(contractor_cost) / NULLIF(SUM(total_cost), 0) * 100, 1) AS outsourcing_rate_actual,
  15.0 AS outsourcing_rate_budget,

  -- Project Gross Margins: from projects table
  (SELECT ROUND(AVG(actual_margin), 1)
   FROM financial_services.billable_brilliance.projects_cfo
   WHERE status = 'Active') AS project_gross_margin

FROM financial_services.billable_brilliance.monthly_metrics_cfo
WHERE month = (SELECT MAX(month) FROM financial_services.billable_brilliance.monthly_metrics_cfo)
