-- Dataset: Top Consultants on the Bench
-- Powers: Workflow table showing available FTEs sorted by days on bench
-- Columns: Name, Title, Days Since Last Staffing, Skills, Career Advisor

SELECT
  employee_id,
  full_name,
  position,
  seniority_level,
  skills,
  region,
  service_line,
  career_advisor,
  bench_start_date,
  DATEDIFF(CURRENT_DATE(), bench_start_date) AS days_on_bench,
  billing_rate,
  cost_rate
FROM financial_services.billable_brilliance.employees_cfo
WHERE is_available = TRUE
  AND employee_type = 'FTE'
ORDER BY days_on_bench DESC
