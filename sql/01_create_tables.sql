-- IT Service Desk database
-- Four connected tables: teams, categories, tickets, ticket_events

DROP TABLE IF EXISTS ticket_events, tickets, categories, teams;

-- One row per support team
CREATE TABLE teams (
    team_id    INTEGER PRIMARY KEY,
    team_name  TEXT NOT NULL
);

-- One row per type of problem
CREATE TABLE categories (
    category_id    INTEGER PRIMARY KEY,
    category_name  TEXT NOT NULL
);

-- One row per ticket (the summary from clean_data.py)
CREATE TABLE tickets (
    ticket_id            TEXT PRIMARY KEY,
    opened_at            TIMESTAMP NOT NULL,
    resolved_at          TIMESTAMP,
    closed_at            TIMESTAMP,
    priority             TEXT NOT NULL,
    impact               TEXT NOT NULL,
    urgency              TEXT NOT NULL,
    category_id          INTEGER REFERENCES categories (category_id),
    contact_type         TEXT,
    first_team_id        INTEGER REFERENCES teams (team_id),
    final_team_id        INTEGER REFERENCES teams (team_id),
    reassignments        INTEGER NOT NULL,
    reopens              INTEGER NOT NULL,
    updates              INTEGER NOT NULL,
    used_knowledge_base  BOOLEAN,
    met_sla              BOOLEAN NOT NULL,
    hours_to_resolve     NUMERIC(8, 1)
);

-- One row per update to a ticket (the original event log)
CREATE TABLE ticket_events (
    event_id       SERIAL PRIMARY KEY,
    ticket_id      TEXT NOT NULL REFERENCES tickets (ticket_id),
    update_number  INTEGER NOT NULL,
    state          TEXT NOT NULL,
    team_id        INTEGER REFERENCES teams (team_id),
    reassignments  INTEGER NOT NULL,
    reopens        INTEGER NOT NULL,
    met_sla        BOOLEAN NOT NULL,
    updated_at     TIMESTAMP NOT NULL
);