
-- Create servers table
CREATE TABLE IF NOT EXISTS servers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    hostname VARCHAR(255) NOT NULL,
    port INTEGER NOT NULL CHECK (port BETWEEN 1 AND 65535),
    environment VARCHAR(20) NOT NULL
        CHECK (environment IN ('Development', 'Testing', 'Production')),
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create health_checks table
CREATE TABLE IF NOT EXISTS health_checks (
    id SERIAL PRIMARY KEY,
    server_id INTEGER NOT NULL,
    status VARCHAR(20) NOT NULL
        CHECK (status IN ('Online', 'Offline')),
    response_time_ms INTEGER,
    checked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    message TEXT,

    CONSTRAINT fk_server
        FOREIGN KEY (server_id)
        REFERENCES servers(id)
        ON DELETE CASCADE
);

-- Create an index for faster health-check history lookup
CREATE INDEX IF NOT EXISTS idx_health_checks_server_id
ON health_checks(server_id);

CREATE INDEX IF NOT EXISTS idx_health_checks_checked_at
ON health_checks(checked_at);
