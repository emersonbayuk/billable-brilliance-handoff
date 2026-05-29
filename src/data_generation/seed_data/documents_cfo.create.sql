CREATE TABLE __CATALOG_SCHEMA__.documents_cfo (
  document_id INT COMMENT 'Unique document identifier',
  document_type STRING COLLATE UTF8_BINARY COMMENT 'Type: rfp, sow, project_history',
  reference_id STRING COLLATE UTF8_BINARY COMMENT 'Foreign key reference, e.g. RFP001, P001',
  title STRING COLLATE UTF8_BINARY COMMENT 'Document title',
  content STRING COLLATE UTF8_BINARY COMMENT 'Full document text for VSI indexing and agent retrieval',
  file_path STRING COLLATE UTF8_BINARY COMMENT 'Volume path to the stored file',
  created_date DATE COMMENT 'Date document was generated')
USING delta
COMMENT 'Unstructured document content for Vector Search indexing and agent RAG'
TBLPROPERTIES (
  'delta.enableChangeDataFeed' = 'true',
  'delta.enableRowTracking' = 'true',
  'delta.feature.appendOnly' = 'supported',
  'delta.feature.changeDataFeed' = 'supported',
  'delta.feature.domainMetadata' = 'supported',
  'delta.feature.invariants' = 'supported',
  'delta.feature.rowTracking' = 'supported',
  'delta.minReaderVersion' = '1',
  'delta.minWriterVersion' = '7',
  'delta.parquet.compression.codec' = 'zstd')
