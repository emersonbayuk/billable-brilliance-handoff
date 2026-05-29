CREATE TABLE __CATALOG_SCHEMA__.projects_cfo (
  project_id INT COMMENT 'Unique identifier for the project',
  project_name STRING COLLATE UTF8_BINARY COMMENT 'Display name of the project engagement',
  client_name STRING COLLATE UTF8_BINARY COMMENT 'Client organization name',
  partner_name STRING COLLATE UTF8_BINARY COMMENT 'Senior partner responsible for the project. Key for filtering by partner',
  region STRING COLLATE UTF8_BINARY COMMENT 'Geographic region: AMER, EMEA, APAC, or LATAM',
  office STRING COLLATE UTF8_BINARY COMMENT 'Specific office location such as New York, Chicago, London',
  industry STRING COLLATE UTF8_BINARY COMMENT 'Industry vertical of the client',
  practice_area STRING COLLATE UTF8_BINARY COMMENT 'Consulting practice area such as Strategy, Technology, Tax, Audit',
  status STRING COLLATE UTF8_BINARY COMMENT 'Project status: Active, Complete, or On Hold',
  contract_value DOUBLE COMMENT 'Total contract value in dollars',
  start_date DATE,
  end_date DATE,
  margin_target DOUBLE COMMENT 'Target gross margin percentage. Firm standard is 35 percent',
  actual_margin DOUBLE COMMENT 'Current actual gross margin percentage. When far below margin_target it signals senior-heavy staffing mix problem',
  total_billed_revenue DOUBLE,
  total_costs DOUBLE,
  staffed_headcount INT COMMENT 'Number of people currently staffed on the project',
  rfp_id INT,
  required_skills ARRAY<STRING COLLATE UTF8_BINARY> COMMENT 'Array of skills needed for this project. Uses the same vocabulary as employees_cfo.skills. Projects requiring scarce skills like AI, Tax SME, SQL, Healthcare SME often need contractor fills')
USING delta
COMMENT 'Active and completed client engagements with contract values, margin targets vs actuals, partner assignments, and required skills. The firm standard margin_target is 35 percent. When actual_margin is significantly below margin_target, the project has a staffing mix problem, typically too many senior resources (Principals, Senior Managers) on a fixed-price contract whose price was set assuming a balanced seniority mix. Required_skills uses the same vocabulary as employees_cfo.skills, enabling joins to find which projects need scarce skills.'
TBLPROPERTIES (
  'delta.enableRowTracking' = 'true',
  'delta.feature.appendOnly' = 'supported',
  'delta.feature.domainMetadata' = 'supported',
  'delta.feature.invariants' = 'supported',
  'delta.feature.rowTracking' = 'supported',
  'delta.minReaderVersion' = '1',
  'delta.minWriterVersion' = '7',
  'delta.parquet.compression.codec' = 'zstd')
