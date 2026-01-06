# WonderWash

A modern Python project for managing DevRev accounts.

## Setup

1. Create a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set environment variables:
```bash
export DEVREV_API_TOKEN="your-api-key-here"
export DEVREV_USER_ID="DEVU-xxxxx"  # Your Dev user ID
```

## Creating Demo Accounts

To create multiple demo accounts from a CSV file:

1. Prepare a CSV file with account data (see `accounts_template.csv` for format)
2. Run the script:
```bash
python src/create_accounts.py accounts.csv
```

### CSV Format

The CSV file should have the following columns:
- `display_name` (required): Name of the account
- `description` (optional): Description of the account
- `domains` (optional): Comma-separated list of domains (e.g., "acme.com,example.com")
- `websites` (optional): Comma-separated list of websites (e.g., "www.acme.com,www.example.com")
- `tier` (optional): Account tier (must be: tier_1, tier_2, or tier_3)
- `external_refs` (optional): Comma-separated list of external references
- `deal_size` (optional): Deal size in USD (e.g., "500000" or "$500,000")
- `arr` (optional): Annual Recurring Revenue in USD (e.g., "1200000" or "$1,200,000")

All created accounts will be linked to your DevRev profile (specified by `DEVREV_USER_ID`).

## Development

- Source code is in `src/`
- Tests are in `tests/`
- Configuration files are in the root directory

## License

MIT

