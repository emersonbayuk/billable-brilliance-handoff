CREATE TABLE __CATALOG_SCHEMA__.employees_cfo (
  employee_id BIGINT COMMENT 'Unique identifier for the employee',
  full_name STRING COLLATE UTF8_BINARY COMMENT 'Employee full name',
  position STRING COLLATE UTF8_BINARY COMMENT 'Job title or position name',
  service_line STRING COLLATE UTF8_BINARY COMMENT 'Business service line the employee belongs to',
  location STRING COLLATE UTF8_BINARY COMMENT 'Office location',
  region STRING COLLATE UTF8_BINARY COMMENT 'Geographic region: AMER, EMEA, APAC, or LATAM',
  skills STRING COLLATE UTF8_BINARY COMMENT 'Array of skill tags from the standard vocabulary. Scarce skills with low internal supply: AI, Tax SME, SQL, Healthcare SME. Abundant skills: Python, Data Engineering, Excel, Project Management, FINS SME, Audit SME, Accounting SME',
  available STRING COLLATE UTF8_BINARY COMMENT 'Indicates the current availability status of the employee for new projects or assignments, helping in resource planning.',
  biography STRING COLLATE UTF8_BINARY COMMENT 'A brief overview of the employee\'s professional background and experiences, providing context for their skills and roles.',
  skills_embed STRING COLLATE UTF8_BINARY COMMENT 'A pre-embedded, normalized representation of the employee\'s skills, which can be used for advanced analytics and matching with project requirements.',
  hourly_rate DOUBLE COMMENT 'The rate charged per hour for the employee\'s services, which is essential for budgeting and financial planning.',
  profit_margin DOUBLE COMMENT 'The percentage of profit generated from the employee\'s work, which is important for assessing financial performance and project viability.',
  seniority_level STRING COLLATE UTF8_BINARY COMMENT 'Partner, Principal, Senior Manager, Manager, Senior Consultant, Consultant, or Associate. Higher seniority equals higher billing and cost rates but lower expected utilization',
  employee_type STRING COLLATE UTF8_BINARY COMMENT 'FTE (full-time employee), Contractor, or Admin. Contractors cost 30 to 50 percent more than equivalent FTEs for the same work',
  billing_rate DOUBLE COMMENT 'Hourly rate charged to clients in dollars. Partners 450 to 600, Associates 100 to 140',
  cost_rate DOUBLE COMMENT 'Hourly internal cost including salary and overhead in dollars. Used with billing_rate to calculate staffing margin',
  is_available BOOLEAN COMMENT 'True if employee is on the bench and not currently staffed to any project. Available for new assignments',
  bench_start_date DATE COMMENT 'Date the employee became available on the bench. Used to calculate days since last staffing',
  utilization_current DOUBLE COMMENT 'Current month utilization percentage. Equals billable hours divided by available hours times 100',
  career_advisor STRING COLLATE UTF8_BINARY COMMENT 'Name of the employees career advisor or mentor. Notified when staffing changes are proposed')
USING delta
COMMENT 'Master employee roster for the professional services firm. Contains FTEs, contractors, and admin staff with seniority levels (Partner through Associate), billing and cost rates, current utilization percentage, bench availability, and skill arrays. Skills vocabulary: AI, SQL, Python, Data Engineering, Excel, Project Management, Tax SME, Healthcare SME, FINS SME, Audit SME, Accounting SME. Scarce skills with insufficient internal supply: AI, Tax SME, SQL, Healthcare SME. Seniority hierarchy from highest to lowest: Partner, Principal, Senior Manager, Manager, Senior Consultant, Consultant, Associate. Higher seniority means higher billing and cost rates.'
TBLPROPERTIES (
  'delta.checkpoint.writeStatsAsJson' = 'false',
  'delta.checkpoint.writeStatsAsStruct' = 'true',
  'delta.columnMapping.mode' = 'name',
  'delta.enableChangeDataFeed' = 'true',
  'delta.feature.appendOnly' = 'supported',
  'delta.feature.changeDataFeed' = 'supported',
  'delta.feature.columnMapping' = 'supported',
  'delta.feature.invariants' = 'supported',
  'delta.minReaderVersion' = '2',
  'delta.minWriterVersion' = '7')
