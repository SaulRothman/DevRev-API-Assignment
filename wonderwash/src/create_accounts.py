"""Script to create demo accounts in DevRev and link them to your profile."""

import requests
import csv
import os
import sys
from typing import List, Dict, Optional


# Get configuration from environment variables
DEVREV_API_TOKEN = os.getenv("DEVREV_API_TOKEN")
DEVREV_USER_ID = os.getenv("DEVREV_USER_ID")  # Your Dev user ID to own the accounts

# API endpoint
ACCOUNTS_CREATE_URL = "https://api.devrev.ai/accounts.create"

headers = {
    "Authorization": f"Bearer {DEVREV_API_TOKEN}",
    "Content-Type": "application/json",
}


def validate_config():
    """Validate that required environment variables are set."""
    if not DEVREV_API_TOKEN:
        print("ERROR: DEVREV_API_TOKEN environment variable is not set!")
        print("Please set it before running: export DEVREV_API_TOKEN='your-api-key'")
        return False
    
    if not DEVREV_USER_ID:
        print("ERROR: DEVREV_USER_ID environment variable is not set!")
        print("Please set it before running: export DEVREV_USER_ID='DEVU-xxxxx'")
        print("This is your Dev user ID that will own the created accounts.")
        return False
    
    return True


def read_accounts_csv(file_name: str) -> List[Dict]:
    """
    Reads a CSV file and returns a list of dictionaries.
    Each row becomes a dictionary with column names as keys.
    
    Expected CSV columns:
    - display_name (required): Name of the account
    - description (optional): Description of the account
    - domains (optional): Comma-separated list of domains
    - websites (optional): Comma-separated list of websites
    - tier (optional): Account tier (tier_1, tier_2, or tier_3)
    - external_refs (optional): Comma-separated list of external references
    - deal_size (optional): Deal size in USD (stored as custom field)
    - arr (optional): Annual Recurring Revenue in USD (stored as custom field)
    """
    try:
        accounts = []
        with open(file_name, "r", newline="", encoding="utf-8") as csvfile:
            dict_reader = csv.DictReader(csvfile)
            for row in dict_reader:
                accounts.append(row)
        return accounts
    except FileNotFoundError:
        print(f"ERROR: File '{file_name}' not found")
        return []
    except Exception as e:
        print(f"ERROR reading CSV: {str(e)}")
        return []


def build_account_payload(csv_row: Dict) -> Dict:
    """
    Builds a DevRev account payload from a CSV row.
    
    According to the API docs:
    - display_name is required
    - owned_by is an array of Dev user IDs
    """
    payload = {
        "display_name": csv_row["display_name"],
        "owned_by": [DEVREV_USER_ID],  # Link to your profile
    }
    
    # Optional fields
    description_parts = []
    if csv_row.get("description"):
        description_parts.append(csv_row["description"])
    
    # Add deal_size and ARR to description if provided
    deal_info = []
    if csv_row.get("deal_size"):
        deal_info.append(f"Deal Size: ${int(csv_row['deal_size']):,}")
    if csv_row.get("arr"):
        deal_info.append(f"ARR: ${int(csv_row['arr']):,}")
    
    if deal_info:
        description_parts.append(" | ".join(deal_info))
    
    if description_parts:
        payload["description"] = "\n\n".join(description_parts)
    
    if csv_row.get("domains"):
        # Handle comma-separated domains
        domains = [d.strip() for d in csv_row["domains"].split(",") if d.strip()]
        if domains:
            payload["domains"] = domains
    
    if csv_row.get("websites"):
        # Handle comma-separated websites
        websites = [w.strip() for w in csv_row["websites"].split(",") if w.strip()]
        if websites:
            payload["websites"] = websites
    
    if csv_row.get("tier"):
        payload["tier"] = csv_row["tier"]
    
    if csv_row.get("external_refs"):
        # Handle comma-separated external refs
        external_refs = [r.strip() for r in csv_row["external_refs"].split(",") if r.strip()]
        if external_refs:
            payload["external_refs"] = external_refs
    
    return payload


def create_account(payload: Dict) -> Optional[Dict]:
    """
    Makes a POST request to DevRev API to create an account.
    Returns the API response if successful, None if failed.
    """
    try:
        response = requests.post(ACCOUNTS_CREATE_URL, json=payload, headers=headers)
        response.raise_for_status()
        api_result = response.json()
        return api_result
    except requests.exceptions.HTTPError as e:
        print(f"HTTP error occurred: {e}")
        if e.response is not None:
            try:
                error_response = e.response.json()
                print(f"API Error Details: {error_response}")
                if isinstance(error_response, dict):
                    if 'errors' in error_response:
                        print(f"Validation errors: {error_response['errors']}")
                    if 'error' in error_response:
                        print(f"Error: {error_response['error']}")
            except:
                print(f"Response text: {e.response.text}")
                print(f"Response status: {e.response.status_code}")
        return None
    except requests.exceptions.RequestException as e:
        print(f"Request error occurred: {e}")
        return None


def create_accounts_from_csv(csv_file: str):
    """
    Main function to read CSV file and create accounts in DevRev.
    Tracks success/failure counts and provides summary.
    """
    # Read accounts from CSV
    accounts = read_accounts_csv(csv_file)
    
    if not accounts:
        print("No accounts found in CSV file or file is empty.")
        return
    
    created_count = 0
    failed_count = 0
    
    print(f"\nProcessing {len(accounts)} account(s) from CSV...")
    print("=" * 60)
    
    # Process each account
    for idx, account_row in enumerate(accounts, 1):
        try:
            # Validate required field
            if not account_row.get("display_name"):
                print(f"⚠ Row {idx}: Skipping - missing required 'display_name' field")
                failed_count += 1
                continue
            
            # Build payload
            payload = build_account_payload(account_row)
            
            # Debug: print payload for first item
            if created_count + failed_count == 0:
                print(f"Debug - First payload: {payload}")
            
            # Create account via API
            print(f"\nCreating account: {account_row['display_name']}...")
            api_result = create_account(payload)
            
            # Check if the API call succeeded
            if api_result:
                account = api_result.get("account", {})
                account_id = account.get("id", "Unknown ID")
                display_id = account.get("display_id", "Unknown")
                print(f"✓ Created successfully! ID: {account_id} (Display ID: {display_id})")
                created_count += 1
            else:
                print(f"✗ Failed to create account: {account_row['display_name']}")
                failed_count += 1
        
        except KeyError as e:
            print(f"Missing required CSV field: {e}")
            failed_count += 1
        except Exception as e:
            print(f"Unexpected error: {e}")
            failed_count += 1
    
    # Print summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"Successfully created: {created_count}")
    print(f"Failed: {failed_count}")
    print(f"Total processed: {len(accounts)}")
    print("=" * 60 + "\n")


def create_single_account(display_name: str, description: Optional[str] = None,
                         domains: Optional[List[str]] = None,
                         websites: Optional[List[str]] = None,
                         tier: Optional[str] = None):
    """
    Helper function to create a single account programmatically.
    """
    payload = {
        "display_name": display_name,
        "owned_by": [DEVREV_USER_ID],
    }
    
    if description:
        payload["description"] = description
    if domains:
        payload["domains"] = domains
    if websites:
        payload["websites"] = websites
    if tier:
        payload["tier"] = tier
    
    return create_account(payload)


if __name__ == "__main__":
    # Validate configuration
    if not validate_config():
        sys.exit(1)
    
    # Check for command-line arguments
    if len(sys.argv) < 2:
        print("Usage: python create_accounts.py <csv_file>")
        print("\nExample:")
        print("  python create_accounts.py accounts.csv")
        print("\nEnvironment variables required:")
        print("  export DEVREV_API_TOKEN='your-api-key'")
        print("  export DEVREV_USER_ID='DEVU-xxxxx'")
        sys.exit(1)
    
    csv_file = sys.argv[1]
    
    try:
        create_accounts_from_csv(csv_file)
    except Exception as e:
        print(f"Migration failed: {str(e)}")
        sys.exit(1)


