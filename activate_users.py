# -*- coding: utf-8 -*-
"""
Script to activate DevRev users from a CSV file.
"""

import requests
import csv
import os
import sys

# Get API token from environment variable
DEVREV_API_TOKEN = os.getenv("DEVREV_API_TOKEN")

# Validate that API token is set
if not DEVREV_API_TOKEN:
    print("ERROR: DEVREV_API_TOKEN environment variable is not set!")
    print("Please set it before running: export DEVREV_API_TOKEN='your-api-key'")
    exit(1)

# API endpoint
ACTIVATE_USER_URL = "https://api.devrev.ai/dev-users.activate"

headers = {
    "Authorization": f"Bearer {DEVREV_API_TOKEN}",
    "Content-Type": "application/json",
}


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
        result = response.json()
        return True, result
    except requests.exceptions.HTTPError as e:
        error_details = {}
        if e.response is not None:
            try:
                error_details = e.response.json()
            except:
                error_details = {"text": e.response.text}
        return False, error_details
    except requests.exceptions.RequestException as e:
        return False, {"error": str(e)}


def readUsersFromCSV(filename):
    """
    Reads user data from a CSV file.
    
    Expected CSV format should have an 'id' column.
    
    Args:
        filename: Path to CSV file
    
    Returns:
        list: List of user dictionaries with id field
    """
    users = []
    try:
        with open(filename, "r", newline="", encoding="utf-8") as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                user_id = row.get("id", "").strip()
                if user_id:  # Only add if ID is provided
                    users.append({
                        "id": user_id,
                        "email": row.get("email", ""),
                        "full_name": row.get("full_name", ""),
                        "display_name": row.get("display_name", ""),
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
    Main function to activate DevRev users from CSV.
    
    Usage:
        python3 activate_users.py dev_users_20251222_192326.csv
    """
    if len(sys.argv) < 2:
        print("Usage: python3 activate_users.py <csv_file>")
        print("\nExample:")
        print("  python3 activate_users.py dev_users_20251222_192326.csv")
        exit(1)
    
    csv_file = sys.argv[1]
    
    print("="*60)
    print("Activating DevRev Users")
    print("="*60)
    print(f"\nReading users from: {csv_file}\n")
    
    users = readUsersFromCSV(csv_file)
    
    if not users:
        print("No users found in CSV file. Exiting.")
        exit(1)
    
    print(f"Found {len(users)} user(s) to activate...\n")
    
    activated_count = 0
    failed_count = 0
    
    for i, user in enumerate(users, 1):
        user_id = user["id"]
        email = user.get("email", "Unknown")
        full_name = user.get("full_name", "")
        
        display_name = full_name if full_name else email
        print(f"[{i}/{len(users)}] Activating: {display_name}...", end=" ")
        
        success, result = activateDevUser(user_id)
        
        if success:
            print("✓ Activated")
            activated_count += 1
        else:
            print("✗ Failed")
            if isinstance(result, dict):
                error_type = result.get("type", "unknown")
                error_msg = result.get("message", "Unknown error")
                print(f"    Error: {error_type} - {error_msg}")
            failed_count += 1
    
    # Print summary
    print("\n" + "="*60)
    print("Summary:")
    print(f"  Successfully activated: {activated_count}")
    print(f"  Failed: {failed_count}")
    print(f"  Total processed: {len(users)}")
    print("="*60)


if __name__ == "__main__":
    main()




