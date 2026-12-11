CREATE TABLE IF NOT EXISTS portfolio_investigations (id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, visitor text NOT NULL, request_id text NOT NULL, payment jsonb NOT NULL, result jsonb NOT NULL, created_at timestamptz NOT NULL DEFAULT now());
CREATE INDEX IF NOT EXISTS portfolio_visitor_recent ON portfolio_investigations(visitor, id DESC);
CREATE INDEX IF NOT EXISTS portfolio_request_recent ON portfolio_investigations(visitor, request_id, id DESC);
