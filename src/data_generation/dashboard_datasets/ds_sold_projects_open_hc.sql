-- Dataset: Sold Projects with Open Headcount (Slot 4)
-- Powers: Combo chart — bars = total contract value ($M), line = open headcount
-- 12 months: 6 past + 6 forecast (is_forecast flag for styling)
-- Narrative: demand growing, open positions growing faster = money left on the table

SELECT
  month,
  ROUND(sold_contract_value / 1000000, 2) AS sold_contract_value_m,
  sold_contract_value,
  open_headcount,
  is_forecast
FROM financial_services.billable_brilliance.sold_projects_monthly_cfo
ORDER BY month
