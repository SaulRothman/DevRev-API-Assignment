-- First, check what tables exist in the database
SELECT name 
FROM sqlite_master 
WHERE type='table' 
ORDER BY name;

-- Create the ticket_state_tracker table if it doesn't exist
CREATE TABLE IF NOT EXISTS ticket_state_tracker (
    id VARCHAR,
    state VARCHAR,
    modified_date TIMESTAMP,
    prev_state VARCHAR
);

-- Basic query to view all ticket state tracker records
SELECT 
    id,
    state,
    modified_date,
    prev_state
FROM ticket_state_tracker
ORDER BY modified_date DESC;

-- View recent state changes (last 30 days) - SQLite version
SELECT 
    id,
    state,
    modified_date,
    prev_state,
    CASE 
        WHEN prev_state IS NULL THEN 'Initial State'
        ELSE prev_state || ' → ' || state
    END AS state_transition
FROM ticket_state_tracker
WHERE modified_date >= datetime('now', '-30 days')
ORDER BY modified_date DESC;

-- View state changes grouped by current state
SELECT 
    state,
    COUNT(*) AS count,
    MAX(modified_date) AS last_modified,
    MIN(modified_date) AS first_modified
FROM ticket_state_tracker
GROUP BY state
ORDER BY count DESC;

-- View state transitions (showing what states tickets moved from/to)
SELECT 
    prev_state,
    state AS current_state,
    COUNT(*) AS transition_count,
    MAX(modified_date) AS last_transition
FROM ticket_state_tracker
WHERE prev_state IS NOT NULL
GROUP BY prev_state, state
ORDER BY transition_count DESC;

-- View tickets with their state history (most recent first per ticket)
SELECT 
    id,
    state,
    prev_state,
    modified_date,
    ROW_NUMBER() OVER (PARTITION BY id ORDER BY modified_date DESC) AS state_sequence
FROM ticket_state_tracker
ORDER BY id, modified_date DESC;

-- View all records with formatted dates - SQLite version
SELECT 
    id,
    state,
    datetime(modified_date) AS modified_date_formatted,
    prev_state,
    ROUND((julianday('now') - julianday(modified_date)) * 24, 2) AS hours_ago
FROM ticket_state_tracker
ORDER BY modified_date DESC;

