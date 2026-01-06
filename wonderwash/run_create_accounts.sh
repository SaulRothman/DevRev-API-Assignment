#!/bin/bash
# Helper script to run account creation with environment variables

# Set your DevRev credentials here
export DEVREV_API_TOKEN="${DEVREV_API_TOKEN:-your-api-key-here}"
export DEVREV_USER_ID="${DEVREV_USER_ID:-your-dev-user-id-here}"

# Run the script
python3 src/create_accounts.py accounts_template.csv


