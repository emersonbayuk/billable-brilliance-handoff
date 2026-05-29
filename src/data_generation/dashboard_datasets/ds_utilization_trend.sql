-- Dataset: Utilization Trend (DEMAND)
-- Powers: Multi-line chart with one line per seniority cohort over 12 months
-- X-axis: month, Y-axis: utilization %, Lines: seniority_level
-- is_forecast distinguishes historical (solid) from forecast (dotted) months
-- Key story: Sr Consultants dip below Managers/Sr Managers in last 2 past months + forecast

SELECT
  month,
  seniority_level,
  is_forecast,
  ROUND(SUM(billable_hours) / NULLIF(SUM(available_hours), 0) * 100, 1) AS utilization_pct,
  SUM(total_headcount) AS headcount
FROM financial_services.billable_brilliance.monthly_metrics_cfo
GROUP BY month, seniority_level, is_forecast
ORDER BY month, seniority_level
