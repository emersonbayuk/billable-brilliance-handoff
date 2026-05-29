CREATE TABLE __CATALOG_SCHEMA__.skill_demand_supply_cfo (
  month DATE,
  skill STRING COLLATE UTF8_BINARY,
  skill_type STRING COLLATE UTF8_BINARY,
  demand_headcount INT,
  supply_headcount INT,
  gap_headcount INT,
  contractor_fills INT,
  contractor_cost DOUBLE,
  gap_severity STRING COLLATE UTF8_BINARY,
  is_forecast BOOLEAN)
USING delta
COMMENT 'Monthly skill demand vs internal FTE supply. Positive gap_headcount means demand exceeds supply, filled by contractors at 30-50% cost premium. Critical gaps in AI, Tax SME, SQL, Healthcare SME are the root cause of rising contractor costs visible in monthly_metrics_cfo.'
TBLPROPERTIES (
  'delta.enableRowTracking' = 'true',
  'delta.feature.appendOnly' = 'supported',
  'delta.feature.domainMetadata' = 'supported',
  'delta.feature.invariants' = 'supported',
  'delta.feature.rowTracking' = 'supported',
  'delta.minReaderVersion' = '1',
  'delta.minWriterVersion' = '7',
  'delta.parquet.compression.codec' = 'zstd')
