CREATE TABLE __CATALOG_SCHEMA__.project_staffing_cfo (
  staffing_id INT COMMENT 'Unique identifier for this staffing assignment',
  project_id INT COMMENT 'Foreign key to projects_cfo.project_id',
  employee_id INT COMMENT 'Foreign key to employees_cfo.employee_id',
  employee_name STRING COLLATE UTF8_BINARY COMMENT 'Employee full name denormalized for easy display',
  role_on_project STRING COLLATE UTF8_BINARY COMMENT 'The role this employee plays on this project such as Lead Architect or Data Engineer',
  seniority_level STRING COLLATE UTF8_BINARY COMMENT 'Seniority level denormalized from employees_cfo for aggregation',
  hours_per_week DOUBLE COMMENT 'Hours per week allocated to this project',
  billing_rate DOUBLE COMMENT 'Effective billing rate for this seat on this project in dollars per hour. On fixed-price contracts this is constrained by contract value',
  cost_rate DOUBLE COMMENT 'Internal cost rate for this employee in dollars per hour',
  staffing_margin DOUBLE COMMENT 'Per-seat margin percentage. Equals (billing_rate minus cost_rate) divided by billing_rate times 100. Low margins on senior resources indicate the staffing mix problem',
  start_date DATE,
  end_date DATE,
  is_active BOOLEAN COMMENT 'Whether this assignment is currently active',
  employee_type STRING COLLATE UTF8_BINARY COMMENT 'FTE or Contractor. Contractor assignments typically fill skill gaps where internal FTE supply is insufficient at 30 to 50 percent cost premium')
USING delta
COMMENT 'Employee-to-project staffing assignments with per-seat margin data. Staffing_margin equals (billing_rate minus cost_rate) divided by billing_rate times 100. On fixed-price contracts, billing_rate is constrained by contract value divided by (headcount times weeks times 40 hours). When senior resources are assigned, their high cost_rate produces low staffing_margin. Employee_type distinguishes FTE from Contractor assignments. Contractors fill skill gaps at 30 to 50 percent cost premium over equivalent FTEs.'
TBLPROPERTIES (
  'delta.enableRowTracking' = 'true',
  'delta.feature.appendOnly' = 'supported',
  'delta.feature.domainMetadata' = 'supported',
  'delta.feature.invariants' = 'supported',
  'delta.feature.rowTracking' = 'supported',
  'delta.minReaderVersion' = '1',
  'delta.minWriterVersion' = '7',
  'delta.parquet.compression.codec' = 'zstd')
