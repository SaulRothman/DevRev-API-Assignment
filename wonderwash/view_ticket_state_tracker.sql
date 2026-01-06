-- Step 1: Create the table if it doesn't exist
CREATE TABLE IF NOT EXISTS ticket_state_tracker (
    id VARCHAR,
    state VARCHAR,
    modified_date TIMESTAMP,
    prev_state VARCHAR
);

-- Step 2: View all records from ticket_state_tracker
SELECT 
    id,
    state,
    modified_date,
    prev_state
FROM ticket_state_tracker
ORDER BY modified_date DESC;


