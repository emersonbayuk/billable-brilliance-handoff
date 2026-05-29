-- Dataset: Skill Demand vs Supply (BRIDGE TABLE)
-- Powers: Genie root cause analysis + optional dashboard visualization
-- Shows which skills have gaps driving contractor usage
-- Key insight: AI, Tax SME, SQL, Healthcare SME have Critical gaps

SELECT
  month,
  skill,
  skill_type,
  demand_headcount,
  supply_headcount,
  gap_headcount,
  contractor_fills,
  contractor_cost,
  gap_severity,
  is_forecast
FROM financial_services.billable_brilliance.skill_demand_supply_cfo
ORDER BY month, gap_headcount DESC
