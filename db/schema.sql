-- ============================================================
-- schema.sql  |  Blood Bank Manager  |  Owner: DB-1
-- Tables: donors, requests, blood_units
-- NOTE: foreign keys are OFF by default in SQLite.
--       database.py (DB-2) must run:  PRAGMA foreign_keys = ON
--       on every new connection.
-- Dates: YYYY-MM-DD   |  Date+time: (YYYY-MM-DD HH:MM:SS) without() -> len=19
-- ============================================================

-- ---------- 1) donors ----------
CREATE TABLE IF NOT EXISTS donors (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT    NOT NULL,
    blood_type    TEXT    NOT NULL
                  CHECK (blood_type IN ('A+','A-','B+','B-','AB+','AB-','O+','O-')),
    birth_date    TEXT    NOT NULL,                 -- age is computed in the logic tier (R4)
    weight_kg     REAL    NOT NULL CHECK (weight_kg > 0),
    phone         TEXT    NOT NULL UNIQUE CHECK (length(phone) = 11),
    last_donation TEXT,                             -- NULL = never donated
    -- created_at    TEXT    NOT NULL DEFAULT (date('now'))
);

-- ---------- 2) requests ----------
CREATE TABLE IF NOT EXISTS requests (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    hospital     TEXT    NOT NULL,
    blood_type   TEXT    NOT NULL
                 CHECK (blood_type IN ('A+','A-','B+','B-','AB+','AB-','O+','O-')),
    units        INTEGER NOT NULL CHECK (units > 0),
    urgent    INTEGER NOT NULL DEFAULT 0 CHECK (urgent IN (0,1)),   -- R6
    status       TEXT    NOT NULL DEFAULT 'pending'
                 CHECK (status IN ('pending','fulfilled', 'cancelled')),
    created_at   TEXT    NOT NULL CHECK (length(created_at) = 19),        -- with hours, for ordering
    -- fulfilled_at TEXT
);

-- ---------- 3) blood_units (references donors and requests) ----------
CREATE TABLE IF NOT EXISTS blood_units (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    barcode    TEXT    NOT NULL UNIQUE,                                   -- R7
    donor_id   INTEGER NOT NULL,
    blood_type TEXT    NOT NULL
               CHECK (blood_type IN ('A+','A-','B+','B-','AB+','AB-','O+','O-')),
    collected  TEXT    NOT NULL, -- date
    expires    TEXT    NOT NULL CHECK (expires > collected),              -- R2: collected + 35 days (date)
    status     TEXT    NOT NULL DEFAULT 'available'
               CHECK (status IN ('available','issued','expired')),
    request_id INTEGER,                                                   -- NULL until issued
    issued_at  TEXT,
    FOREIGN KEY (donor_id)   REFERENCES donors(id) ON DELETE RESTRICT,   -- 1:N donors -> units
    FOREIGN KEY (request_id) REFERENCES requests(id)
);

-- ---------- Indexes (frequent queries) ----------
CREATE INDEX IF NOT EXISTS idx_requests_queue
    ON requests (status, is_urgent, created_at);
CREATE INDEX IF NOT EXISTS idx_units_valid
    ON blood_units (status, blood_type, expires);
