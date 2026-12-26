-- SQLite dialect. data_source keeps real and simulated rows apart.
PRAGMA foreign_keys = ON;

CREATE TABLE screentime_records (   -- real CSV; deliberately not linked to users
  record_id INTEGER PRIMARY KEY,
  usage_date TEXT NOT NULL,
  app_name TEXT NOT NULL,
  usage_minutes INTEGER NOT NULL CHECK (usage_minutes BETWEEN 0 AND 1440),
  notifications INTEGER NOT NULL CHECK (notifications >= 0),
  times_opened INTEGER NOT NULL CHECK (times_opened >= 0)
);
CREATE TABLE users (
  user_id INTEGER PRIMARY KEY,
  signup_at TEXT NOT NULL,
  country TEXT,
  platform TEXT CHECK (platform IN ('web','ios','android')),
  data_source TEXT NOT NULL DEFAULT 'synthetic'
);
CREATE TABLE sessions (
  session_id INTEGER PRIMARY KEY,
  user_id INTEGER NOT NULL REFERENCES users,
  started_at TEXT NOT NULL,
  ended_at TEXT NOT NULL,
  CHECK (ended_at >= started_at),
  UNIQUE (session_id, user_id)
);
CREATE TABLE features (
  feature_id INTEGER PRIMARY KEY,
  name TEXT NOT NULL UNIQUE,
  released_at TEXT NOT NULL
);
CREATE TABLE events (
  event_id INTEGER PRIMARY KEY,
  session_id INTEGER NOT NULL,
  user_id INTEGER NOT NULL,
  feature_id INTEGER REFERENCES features,
  event_name TEXT NOT NULL,
  occurred_at TEXT NOT NULL,
  FOREIGN KEY (session_id, user_id) REFERENCES sessions (session_id, user_id)
);
CREATE TABLE transactions (
  transaction_id INTEGER PRIMARY KEY,
  user_id INTEGER NOT NULL REFERENCES users,
  amount_cents INTEGER NOT NULL,
  currency TEXT NOT NULL,
  status TEXT NOT NULL CHECK (status IN ('paid','failed','refunded')),
  created_at TEXT NOT NULL
);
CREATE TABLE api_requests (
  request_id TEXT PRIMARY KEY,
  session_id INTEGER REFERENCES sessions,
  endpoint TEXT NOT NULL,
  method TEXT NOT NULL,
  status_code INTEGER NOT NULL CHECK (status_code BETWEEN 100 AND 599),
  response_ms REAL NOT NULL CHECK (response_ms >= 0),
  requested_at TEXT NOT NULL
);
CREATE TABLE application_errors (
  error_id INTEGER PRIMARY KEY,
  request_id TEXT REFERENCES api_requests,
  session_id INTEGER REFERENCES sessions,
  error_type TEXT NOT NULL,
  severity TEXT NOT NULL CHECK (severity IN ('warning','error','critical')),
  occurred_at TEXT NOT NULL
);
CREATE INDEX ix_sessions_user_time ON sessions (user_id, started_at);
CREATE INDEX ix_events_user_time ON events (user_id, occurred_at);
CREATE INDEX ix_requests_time ON api_requests (requested_at, endpoint);
CREATE TABLE health_checks (
  checked_at TEXT PRIMARY KEY,
  is_up INTEGER NOT NULL CHECK (is_up IN (0,1))
);
CREATE TABLE injected_incidents (   -- simulator ground truth, used only for evaluation
  incident_id INTEGER PRIMARY KEY,
  started_at TEXT NOT NULL,
  ended_at TEXT NOT NULL,
  kind TEXT NOT NULL CHECK (kind IN ('latency','errors','outage'))
);
