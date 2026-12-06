CREATE ROLE app_crud LOGIN PASSWORD 'app_test';
CREATE ROLE hop_reader LOGIN PASSWORD 'reader_test';
CREATE ROLE hop_etl LOGIN PASSWORD 'etl_test';
GRANT USAGE ON SCHEMA universidade TO app_crud, hop_reader;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA universidade TO app_crud;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA universidade TO app_crud;
GRANT SELECT ON ALL TABLES IN SCHEMA universidade TO hop_reader;
REVOKE ALL ON DATABASE universidade_db FROM PUBLIC;
GRANT CONNECT ON DATABASE universidade_db TO app_crud, hop_reader;
