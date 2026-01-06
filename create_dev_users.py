# -*- coding: utf-8 -*-
"""
Script to create DevRev users and save them to a CSV file.
"""

import requests
import csv
import os
import sys
from datetime import datetime

# Get API token from environment variable
DEVREV_API_TOKEN = os.getenv("DEVREV_API_TOKEN")

# Validate that API token is set
if not DEVREV_API_TOKEN:
    print("ERROR: DEVREV_API_TOKEN environment variable is not set!")
    print("Please set it before running: export DEVREV_API_TOKEN='your-api-key'")
    exit(1)

# API endpoints
CREATE_USER_URL = "https://api.devrev.ai/dev-users.create"
ACTIVATE_USER_URL = "https://api.devrev.ai/dev-users.activate"

headers = {
    "Authorization": f"Bearer {DEVREV_API_TOKEN}",
    "Content-Type": "application/json",
}


def createDevUser(email, full_name=None, state="shadow"):
    """
    Creates a DevRev user.
    
    Args:
        email: User's email address (required)
        full_name: User's full name (optional)
        state: User state - "shadow" for inactive, "active" for active (default: "shadow")
    
    Returns:
        dict: User data if successful, None if failed
    """
    payload = {
        "email": email,
        "state": state
    }
    
    if full_name:
        payload["full_name"] = full_name
    
    try:
        response = requests.post(CREATE_USER_URL, json=payload, headers=headers)
        response.raise_for_status()
        result = response.json()
        
        # Extract user data from response
        dev_user = result.get("dev_user", {})
        return dev_user
        
    except requests.exceptions.HTTPError as e:
        print(f"HTTP error creating user {email}: {e}")
        if e.response is not None:
            try:
                error_response = e.response.json()
                print(f"API Error Details: {error_response}")
            except:
                print(f"Response text: {e.response.text}")
        return None
    except requests.exceptions.RequestException as e:
        print(f"Request error creating user {email}: {e}")
        return None


def activateDevUser(user_id):
    """
    Activates a DevRev user.
    
    Args:
        user_id: The ID of the user to activate
    
    Returns:
        bool: True if successful, False otherwise
    """
    payload = {
        "id": user_id
    }
    
    try:
        response = requests.post(ACTIVATE_USER_URL, json=payload, headers=headers)
        response.raise_for_status()
        return True
    except requests.exceptions.HTTPError as e:
        print(f"HTTP error activating user {user_id}: {e}")
        if e.response is not None:
            try:
                error_response = e.response.json()
                print(f"API Error Details: {error_response}")
                # Try to extract more specific error information
                if isinstance(error_response, dict):
                    if 'errors' in error_response:
                        print(f"Validation errors: {error_response['errors']}")
                    if 'detail' in error_response:
                        print(f"Error detail: {error_response['detail']}")
            except:
                print(f"Response text: {e.response.text}")
                print(f"Response status: {e.response.status_code}")
        return False
    except requests.exceptions.RequestException as e:
        print(f"Request error activating user {user_id}: {e}")
        return False


def saveUsersToCSV(users, filename="dev_users.csv"):
    """
    Saves created users to a CSV file.
    
    Args:
        users: List of user dictionaries
        filename: Output CSV filename
    """
    if not users:
        print("No users to save to CSV.")
        return
    
    # Define CSV columns
    fieldnames = ["id", "email", "full_name", "display_name", "state", "created_at"]
    
    try:
        with open(filename, "w", newline="", encoding="utf-8") as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for user in users:
                # Extract only the fields we want
                row = {
                    "id": user.get("id", ""),
                    "email": user.get("email", ""),
                    "full_name": user.get("full_name", ""),
                    "display_name": user.get("display_name", ""),
                    "state": user.get("state", ""),
                    "created_at": user.get("created_at", ""),
                }
                writer.writerow(row)
        
        print(f"\n✓ Successfully saved {len(users)} user(s) to {filename}")
        
    except Exception as e:
        print(f"Error saving to CSV: {e}")


def readUsersFromCSV(filename):
    """
    Reads user data from a CSV file.
    
    Expected CSV format:
    email,full_name
    user1@example.com,User One
    user2@example.com,User Two
    
    Args:
        filename: Path to CSV file
    
    Returns:
        list: List of user dictionaries
    """
    users = []
    try:
        with open(filename, "r", newline="", encoding="utf-8") as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                email = row.get("email", "").strip()
                if email:  # Only add if email is provided
                    users.append({
                        "email": email,
                        "full_name": row.get("full_name", "").strip() or None
                    })
        return users
    except FileNotFoundError:
        print(f"Error: CSV file '{filename}' not found.")
        return []
    except Exception as e:
        print(f"Error reading CSV file: {e}")
        return []


def main():
    """
    Main function to create multiple DevRev users.
    
    Usage:
        python3 create_dev_users.py                    # Uses default sample users
        python3 create_dev_users.py users.csv           # Reads users from CSV file
        python3 create_dev_users.py --activate          # Creates and activates users
    """
    # Check for command-line arguments
    activate_users = False
    csv_file = None
    
    if len(sys.argv) > 1:
        for arg in sys.argv[1:]:
            if arg == "--activate":
                activate_users = True
            elif arg.endswith(".csv"):
                csv_file = arg
            elif arg in ["-h", "--help"]:
                print("Usage: python3 create_dev_users.py [users.csv] [--activate]")
                print("\nOptions:")
                print("  users.csv    Read users from CSV file (format: email,full_name)")
                print("  --activate   Activate users immediately after creation")
                print("  -h, --help   Show this help message")
                exit(0)
    
    # Get users to create
    if csv_file:
        print(f"Reading users from: {csv_file}")
        users_to_create = readUsersFromCSV(csv_file)
        if not users_to_create:
            print("No users found in CSV file. Exiting.")
            exit(1)
    else:
        # Default sample users to create - modify these as needed
        users_to_create = [
            {"email": "rahamim.yosefi@example.com", "full_name": "Rahamim Yosefi"},
            {"email": "shlomkeh.avrahamson@example.com", "full_name": "Shlomkeh Avrahamson"},
            {"email": "gilad.losnak@example.com", "full_name": "Gilad Losnak"},
            {"email": "azik.anak@example.com", "full_name": "Azik Anak"},
        ]
    
    print("="*60)
    print("Creating DevRev Users")
    print("="*60)
    print(f"\nWill create {len(users_to_create)} user(s)...\n")
    
    created_users = []
    failed_count = 0
    
    for i, user_data in enumerate(users_to_create, 1):
        email = user_data["email"]
        full_name = user_data.get("full_name")
        
        print(f"[{i}/{len(users_to_create)}] Creating user: {email}...", end=" ")
        
        # Create user in "shadow" state (API only allows "shadow" state on creation)
        user = createDevUser(email, full_name, state="shadow")
        
        if user:
            user_id = user.get("id", "Unknown")
            print(f"✓ Created (ID: {user_id})")
            
            # Try to activate user if requested
            # Note: Activation may require additional permissions or UI interaction
            if activate_users:
                print(f"    Activating user...", end=" ")
                if activateDevUser(user_id):
                    print("✓ Activated")
                    user["state"] = "active"  # Update state in user data
                else:
                    print("✗ Activation failed - user remains in shadow state")
                    print("    Note: You may need to activate users through the DevRev UI")
            
            created_users.append(user)
        else:
            print("✗ Failed")
            failed_count += 1
    
    # Save to CSV
    if created_users:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        csv_filename = f"dev_users_{timestamp}.csv"
        saveUsersToCSV(created_users, csv_filename)
    
    # Print summary
    print("\n" + "="*60)
    print("Summary:")
    print(f"  Successfully created: {len(created_users)}")
    print(f"  Failed: {failed_count}")
    print(f"  Total processed: {len(users_to_create)}")
    print("="*60)
    
    if created_users:
        if not activate_users:
            print(f"\nNote: Users were created in 'shadow' (inactive) state.")
            print("This is the only state allowed by the API when creating users.")
            print("To activate them, run with --activate flag, use activate_users.py script,")
            print("or activate them through the DevRev UI.")
        print(f"\nUser details saved to: {csv_filename}")


if __name__ == "__main__":
    main()

