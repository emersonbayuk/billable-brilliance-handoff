CREATE TABLE __CATALOG_SCHEMA__.monthly_metrics_cfo (
  month DATE COMMENT 'First day of the month. 6 months historical plus 6 months forecast',
  seniority_level STRING COLLATE UTF8_BINARY COMMENT 'Partner through Associate. Each seniority level has different utilization expectations and cost rates',
  region STRING COLLATE UTF8_BINARY COMMENT 'Geographic region: AMER, EMEA, APAC, or LATAM',
  total_headcount INT COMMENT 'Actual headcount at this seniority and region for the month',
  budgeted_headcount INT COMMENT 'Budgeted target headcount. When budgeted exceeds actual the firm is understaffed',
  billable_hours DOUBLE,
  available_hours DOUBLE,
  utilization_rate DOUBLE COMMENT 'Percentage of available hours that are billable. Equals billable_hours divided by available_hours times 100',
  total_billing_revenue DOUBLE,
  total_cost DOUBLE,
  contractor_cost DOUBLE COMMENT 'Portion of total cost from contractor labor. Rising contractor cost indicates internal skill gaps being filled externally',
  fte_cost DOUBLE COMMENT 'Portion of total cost from full-time employee labor',
  is_forecast BOOLEAN COMMENT 'False for historical data, true for projected future months')
USING delta
COMMENT 'Monthly aggregated workforce metrics by seniority level and region. Contains 6 months of historical data and 6 months of forecast (is_forecast equals true). Utilization_rate equals billable_hours divided by available_hours times 100. Contractor_cost and fte_cost show the outsourcing mix. Rising contractor_cost indicates internal skill gaps being filled at premium rates. Budgeted_headcount versus total_headcount shows the hiring gap where demand outpaces the ability to recruit.'
TBLPROPERTIES (
  'delta.enableRowTracking' = 'true',
  'delta.feature.appendOnly' = 'supported',
  'delta.feature.domainMetadata' = 'supported',
  'delta.feature.invariants' = 'supported',
  'delta.feature.rowTracking' = 'supported',
  'delta.minReaderVersion' = '1',
  'delta.minWriterVersion' = '7',
  'delta.parquet.compression.codec' = 'zstd')
