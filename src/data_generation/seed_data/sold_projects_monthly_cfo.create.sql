CREATE TABLE __CATALOG_SCHEMA__.sold_projects_monthly_cfo (
  month DATE COMMENT 'First day of the month',
  sold_contract_value DOUBLE COMMENT 'Total dollar value of projects sold or won in this month',
  open_headcount INT COMMENT 'Total unfilled positions across sold projects. Growing open headcount means the firm is winning work it cannot staff',
  is_forecast BOOLEAN COMMENT 'False for historical data, true for projected future months')
USING delta
COMMENT 'Monthly total sold contract value in dollars and unfilled open headcount across sold projects. Growing open_headcount alongside growing sold_contract_value means the firm is winning work it cannot fully staff, representing unrealized revenue and money left on the table. Is_forecast distinguishes historical from projected months.'
TBLPROPERTIES (
  'delta.enableRowTracking' = 'true',
  'delta.feature.appendOnly' = 'supported',
  'delta.feature.domainMetadata' = 'supported',
  'delta.feature.invariants' = 'supported',
  'delta.feature.rowTracking' = 'supported',
  'delta.minReaderVersion' = '1',
  'delta.minWriterVersion' = '7',
  'delta.parquet.compression.codec' = 'zstd')
