DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'app_crud') THEN CREATE ROLE app_crud LOGIN; END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'hop_reader') THEN CREATE ROLE hop_reader LOGIN; END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'hop_etl') THEN CREATE ROLE hop_etl LOGIN; END IF;
END $$;

ALTER ROLE app_crud PASSWORD :'app_pwd';
ALTER ROLE hop_reader PASSWORD :'hop_reader_pwd';
ALTER ROLE hop_etl PASSWORD :'hop_etl_pwd';

GRANT USAGE ON SCHEMA universidade TO app_crud, hop_reader;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA universidade TO app_crud;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA universidade TO app_crud;
GRANT SELECT ON ALL TABLES IN SCHEMA universidade TO hop_reader;

REVOKE ALL ON DATABASE universidade_db FROM PUBLIC;
GRANT CONNECT ON DATABASE universidade_db TO app_crud, hop_reader;
