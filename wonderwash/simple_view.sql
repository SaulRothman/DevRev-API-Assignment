-- Simple query to view ticket_state_tracker
-- Make sure you've created the table first with:
-- CREATE TABLE IF NOT EXISTS ticket_state_tracker (id VARCHAR, state VARCHAR, modified_date TIMESTAMP, prev_state VARCHAR);

SELECT 
    id,
    state,
    modified_date,
    prev_state
FROM ticket_state_tracker
ORDER BY modified_date DESC;


