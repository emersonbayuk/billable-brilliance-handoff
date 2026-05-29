CREATE TABLE __CATALOG_SCHEMA__.employees (
  employee_id BIGINT COMMENT 'A unique identifier assigned to each employee, allowing for easy reference and tracking within the system.',
  full_name STRING COLLATE UTF8_BINARY COMMENT 'The complete name of the employee, which can be used for identification and communication purposes.',
  position STRING COLLATE UTF8_BINARY COMMENT 'The job title or role of the employee within the organization, indicating their responsibilities and level.',
  service_line STRING COLLATE UTF8_BINARY COMMENT 'The specific area of service or expertise that the employee is associated with, which helps in categorizing skills and roles.',
  location STRING COLLATE UTF8_BINARY COMMENT 'The physical or geographical location where the employee is based, which can be relevant for project assignments and resource allocation.',
  region STRING COLLATE UTF8_BINARY COMMENT 'The broader geographical area that encompasses the employee\'s location, useful for regional management and reporting.',
  skills STRING COLLATE UTF8_BINARY COMMENT 'A list of competencies and abilities that the employee possesses, which can be leveraged for project assignments and team formation.',
  available STRING COLLATE UTF8_BINARY COMMENT 'Indicates the current availability status of the employee for new projects or assignments, helping in resource planning.',
  biography STRING COLLATE UTF8_BINARY COMMENT 'A brief overview of the employee\'s professional background and experiences, providing context for their skills and roles.',
  skills_embed STRING COLLATE UTF8_BINARY COMMENT 'A pre-embedded, normalized representation of the employee\'s skills, which can be used for advanced analytics and matching with project requirements.',
  hourly_rate DOUBLE COMMENT 'The rate charged per hour for the employee\'s services, which is essential for budgeting and financial planning.',
  profit_margin DOUBLE COMMENT 'The percentage of profit generated from the employee\'s work, which is important for assessing financial performance and project viability.')
USING delta
COMMENT 'Data on an organizations employees and their skills, used to match those employees to projects and opportunities.'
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
