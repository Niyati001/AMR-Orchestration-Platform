-- Extensions (tables are created by SQLAlchemy ORM on startup)
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;

-- Helpful index hints for time-series queries (applied after ORM creates tables)
-- These run after SQLAlchemy creates tables via CREATE TABLE IF NOT EXISTS
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = 'telemetry_logs') THEN
        CREATE INDEX IF NOT EXISTS idx_tlog_robot_ts ON telemetry_logs (robot_id, timestamp DESC);
        CREATE INDEX IF NOT EXISTS idx_tlog_status ON telemetry_logs (status);
    END IF;
END
$$;
