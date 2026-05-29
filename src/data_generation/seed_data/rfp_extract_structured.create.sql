CREATE TABLE __CATALOG_SCHEMA__.rfp_extract_structured (
  RFP_ID BIGINT COMMENT 'A unique identifier for each Request for Proposal (RFP), allowing for easy tracking and reference.',
  client_name STRING COLLATE UTF8_BINARY COMMENT 'The name of the client who issued the RFP, providing context for the project.',
  project_title STRING COLLATE UTF8_BINARY COMMENT 'The title of the project associated with the RFP, summarizing its main focus.',
  rfp_deadline DATE COMMENT 'The deadline for submitting proposals in response to the RFP, crucial for planning and scheduling.',
  project_timeline STRING COLLATE UTF8_BINARY COMMENT 'An overview of the expected timeline for the project in weeks',
  project_start_date STRING COLLATE UTF8_BINARY COMMENT 'The anticipated start date for the project, helping to align resources and planning.',
  project_region STRING COLLATE UTF8_BINARY COMMENT 'The geographical region where the project will take place, which may influence resource allocation.',
  specific_location STRING COLLATE UTF8_BINARY COMMENT 'Details about the specific location related to the project, providing further context for logistics.',
  required_skills STRING COLLATE UTF8_BINARY COMMENT 'A list of skills required to successfully execute the project, guiding the selection of suitable candidates.',
  required_skills_embed STRING COLLATE UTF8_BINARY COMMENT 'An embedded representation of the required skills, potentially for integration with other systems.',
  primary_industry STRING COLLATE UTF8_BINARY COMMENT 'The main industry relevant to the project, helping to categorize and understand the project\'s context.',
  secondary_industries STRING COLLATE UTF8_BINARY COMMENT 'Additional industries that may be relevant to the project, providing a broader context for analysis.',
  business_context STRING COLLATE UTF8_BINARY COMMENT 'An explanation of the business environment surrounding the project, offering insights into its significance.',
  project_context_description STRING COLLATE UTF8_BINARY COMMENT 'A detailed description of the context in which the project operates, aiding in understanding its objectives.',
  weight_experience_relevance BIGINT COMMENT 'A numerical value representing the importance of experience relevance in the evaluation process.',
  weight_technical_expertise STRING COLLATE UTF8_BINARY COMMENT 'A measure of how critical technical expertise is for the project, influencing proposal assessments.',
  weight_methodology_quality STRING COLLATE UTF8_BINARY COMMENT 'An indicator of the importance of methodology quality in the evaluation of proposals.',
  weight_cost_competitiveness BIGINT COMMENT 'A value reflecting the significance of cost competitiveness in the decision-making process.',
  weight_references BIGINT COMMENT 'A metric indicating the importance of references in evaluating proposals, guiding selection criteria.')
USING delta
COMMENT 'Created by the file upload UI'
TBLPROPERTIES (
  'delta.checkpoint.writeStatsAsJson' = 'false',
  'delta.checkpoint.writeStatsAsStruct' = 'true',
  'delta.enableChangeDataFeed' = 'true',
  'delta.feature.appendOnly' = 'supported',
  'delta.feature.changeDataFeed' = 'supported',
  'delta.feature.invariants' = 'supported',
  'delta.minReaderVersion' = '1',
  'delta.minWriterVersion' = '7')
