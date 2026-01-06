-- Create the ticket_state_tracker table for SQLite
CREATE TABLE IF NOT EXISTS ticket_state_tracker (
    id VARCHAR,
    state VARCHAR,
    modified_date TIMESTAMP,
    prev_state VARCHAR
);

-- Create an index on modified_date for faster queries
CREATE INDEX IF NOT EXISTS idx_ticket_state_tracker_modified_date 
ON ticket_state_tracker(modified_date);

-- Create an index on id for faster lookups
CREATE INDEX IF NOT EXISTS idx_ticket_state_tracker_id 
ON ticket_state_tracker(id);

-- Verify the table was created
SELECT name, sql 
FROM sqlite_master 
WHERE type='table' AND name='ticket_state_tracker';


