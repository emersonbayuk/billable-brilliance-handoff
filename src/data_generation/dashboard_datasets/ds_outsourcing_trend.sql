-- Dataset: Outsourcing Mix Trend (COST)
-- Powers: Stacked bar chart showing contractor vs FTE cost over 12 months
-- X-axis: month, Y-axis stacks: contractor_cost, fte_cost
-- is_forecast distinguishes historical from forecast months
-- Key story: contractor cost spikes in Feb 2026, continues rising in forecast
-- (demand being filled by contractors, not FTEs — compensating for supply gap)

SELECT
  month,
  is_forecast,
  ROUND(SUM(contractor_cost), 0) AS contractor_cost,
  ROUND(SUM(fte_cost), 0) AS fte_cost,
  ROUND(SUM(total_cost), 0) AS total_cost,
  ROUND(SUM(contractor_cost) / NULLIF(SUM(total_cost), 0) * 100, 1) AS contractor_pct
FROM financial_services.billable_brilliance.monthly_metrics_cfo
GROUP BY month, is_forecast
ORDER BY month
