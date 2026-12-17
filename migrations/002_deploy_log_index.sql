-- 002: an index so "the last good release" is found fast. Additive: it never drops or changes data.
CREATE INDEX IF NOT EXISTS deploy_log_at ON deploy_log (at);
