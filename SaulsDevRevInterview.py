# -*- coding: utf-8 -*-
"""
Spyder Editor

This is a temporary script file.
"""

import requests  # HTTP library for making API calls to DevRev
import csv
import os
import sys

# Get configuration from environment variables
# Set these before running: export DEVREV_API_TOKEN="your-key-here"
DEVREV_API_TOKEN = os.getenv("DEVREV_API_TOKEN")
DEVREV_PART_ID = os.getenv("DEVREV_PART_ID")  # Optional: ID for Part of Product
DEVREV_USER_ID = os.getenv("DEVREV_USER_ID", "DEVU-1")  # Default to DEVU-1 from token

# Validate that API token is set
if not DEVREV_API_TOKEN:
    print("ERROR: DEVREV_API_TOKEN environment variable is not set!")
    print("Please set it before running: export DEVREV_API_TOKEN='your-api-key'")
    exit(1)

def listParts():
    """
    Lists all parts/products from DevRev API to help find the correct PART_ID.
    Returns a list of parts or None if the request fails.
    """
    try:
        # Query the parts.list endpoint
        response = requests.post(PARTS_URL, json={}, headers=headers)
        response.raise_for_status()
        result = response.json()
        
        parts = result.get("parts", [])
        return parts
    except requests.exceptions.HTTPError as e:
        print(f"Error fetching parts: {e}")
        if e.response is not None:
            try:
                error_response = e.response.json()
                print(f"API Error Details: {error_response}")
            except:
                print(f"Response text: {e.response.text}")
        return None
    except requests.exceptions.RequestException as e:
        print(f"Request error occurred: {e}")
        return None


def displayParts():
    """
    Displays available parts/products in a readable format.
    """
    print("\n" + "="*60)
    print("Fetching your Parts/Products from DevRev...")
    print("="*60)
    
    parts = listParts()
    
    if parts is None:
        print("Failed to fetch parts. Please check your API token and try again.")
        return
    
    if not parts:
        print("No parts found in your DevRev instance.")
        print("You may need to create a part/product first in the DevRev UI.")
        return
    
    print(f"\nFound {len(parts)} part(s):\n")
    for i, part in enumerate(parts, 1):
        part_id = part.get("id", "Unknown")
        name = part.get("name", "Unnamed")
        part_type = part.get("type", "unknown")
        print(f"{i}. ID: {part_id}")
        print(f"   Name: {name}")
        print(f"   Type: {part_type}")
        print()
    
    print("="*60)
    print("\nTo use one of these parts, set it as an environment variable:")
    if parts:
        first_part_id = parts[0].get("id", "")
        print(f"  export DEVREV_PART_ID=\"{first_part_id}\"")
    print("="*60 + "\n")


# PART_ID validation will happen in main block (not needed for --list-parts)

URL = "https://api.devrev.ai/works.create"
PARTS_URL = "https://api.devrev.ai/parts.list"

headers = {
    "Authorization": f"Bearer {DEVREV_API_TOKEN}",
    "Content-Type": "application/json",
}


# read from csv
def readCSV(fileName):
    """
    Reads a CSV file and returns a list of dictionaries.
    Each row becomes a dictionary with column names as keys.
    """
    try:
        items = []
        # really freindly fucntion Called DictReader that reads in each row of a csv as a DIct
        with open(fileName, "r", newline="") as csvfile:
            dictReader = csv.DictReader(csvfile)
            for workItem in dictReader:
                items.append(workItem)  # apend to list

            return items
    except FileNotFoundError:
        print("File not found")
        return []
    except Exception as e:
        print(f" error reading CSV: {str(e)}")
        return []


# now i have a list of each row from my csv, i guess now i need to put them int0 devrev


# start building the API call
# priority is a string wit the priotiry
def mapTicketPriorityToSeverity(priority):
    """
    Maps zendesk ticket priorities to DevRev severity levels.
    Handles various priority formats (critical, high, p1, etc.)
    Default: medium
    """
    if not priority:
        return "medium"

    priority = priority.strip().lower()

    mapping = {
        "critical": "blocker",
        "blocker": "blocker",
        "high": "high",
        "medium": "medium",
        "low": "low",
        "p1": "blocker",
        "1": "blocker",
        "urgent": "blocker",
        "p2": "high",
        "2": "high",
        "p3": "medium",
        "3": "medium",
        "p4": "low",
        "4": "low",
    }

    # Default value is medium
    return mapping.get(priority, "medium")


def mapIssuePriorityToPriority(priority):
    """
    Maps Jira issue priorities to DevRev priority levels.
    Handles various priority formats (blocker, high, p1, etc.)
    Default: p2
    """
    if not priority:
        return "p2"

    priority = priority.strip().lower()

    mapping = {
        "blocker": "p0",
        "critical": "p0",
        "urgent": "p0",
        "high": "p1",
        "medium": "p2",
        "low": "p3",
        "p1": "p1",
        "1": "p1",
        "p2": "p2",
        "2": "p2",
        "p3": "p3",
        "3": "p3",
        "p4": "p4",
        "4": "p4",
    }

    # Default value is p2
    return mapping.get(priority, "p2")


def buildTicketPayload(csvRow):
    """
    Builds a DevRev ticket payload from a CSV row.
    Tickets are customer-facing support requests from Zendesk.
    """
    if not DEVREV_PART_ID:
        raise ValueError("DEVREV_PART_ID is required for creating tickets. Please set it as an environment variable.")
    
    payload = {
        "type": "ticket",
        "title": csvRow["title"],
        "body": f"Migrated from CSV (ID: {csvRow['id']})\n\n{csvRow['description']}",  # used AI for this for sure
        "applies_to_part": DEVREV_PART_ID,
        "owned_by": [DEVREV_USER_ID],
        "severity": mapTicketPriorityToSeverity(csvRow["priority"]),
        "is_spam": False,
        "needs_response": True,
        "source_channel": "api",
    }
    return payload


def buildIssuePayload(csvRow):
    """
    Builds a DevRev issue payload from a CSV row.
    Issues are internal development tasks from Jira.
    """
    if not DEVREV_PART_ID:
        raise ValueError("DEVREV_PART_ID is required for creating issues. Please set it as an environment variable.")
    
    payload = {
        "type": "issue",
        "title": csvRow["title"],
        "body": f"Migrated from CSV (ID: {csvRow['id']})\n\n{csvRow['description']}",
        "applies_to_part": DEVREV_PART_ID,
        "owned_by": [DEVREV_USER_ID],
        "priority": mapIssuePriorityToPriority(csvRow["priority"]),
        "developed_with": [DEVREV_PART_ID],
    }
    return payload


# other ways to do this less smooth or just to check the status code, and conditionaly say if its lower than 300 its ok, but if its between 400 and 503 its an error
def constructAPICall(payload):
    """
    Makes a POST request to DevRev API to create a work item.
    Returns the API response if successful, None if failed.
    """
    # now send the post request (remember that json), from this site https://www.geeksforgeeks.org/python/python-requests-tutorial/
    try:
        response = requests.post(URL, json=payload, headers=headers)
        # https://www.geeksforgeeks.org/python/response-raise_for_status-python-requests/
        response.raise_for_status()
        # now saved the result into json, response.json() returns a JSON object of the result (if the result was written in JSON format, if not it raises an error).
        apiResult = response.json()
        return apiResult

    # HTTP Error thrown
    except requests.exceptions.HTTPError as e:
        print(f"HTTP error occurred: {e}")
        # Print the actual error response from the API
        if e.response is not None:
            try:
                error_response = e.response.json()
                print(f"API Error Details: {error_response}")
                # Try to extract more specific error messages
                if isinstance(error_response, dict):
                    if 'errors' in error_response:
                        print(f"Validation errors: {error_response['errors']}")
                    if 'error' in error_response:
                        print(f"Error: {error_response['error']}")
            except:
                print(f"Response text: {e.response.text}")
                print(f"Response status: {e.response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"A request error occurred: {e}")


def connectCSVtoDevRev(csvFile):
    """
    Main migration function. Reads CSV file and creates work items in DevRev.
    Tracks success/failure counts and provides summary.
    """
    # Read in the csv
    items = readCSV(csvFile)

    # If items list is empty
    if not items:
        print("The items object reading from the CSV is empty")
        return

    created_count = 0
    failed_count = 0

    # Go through each work item
    for workItem in items:
        try:
            # set all items to lower case
            workType = workItem.get("type", "").strip().lower()
            # Build the appropriate payload based on type, if ticket...if issue...
            if workType == "ticket":
                payload = buildTicketPayload(workItem)
            elif workType == "issue":
                payload = buildIssuePayload(workItem)
            else:
                # print(f"⚠ Row {index}: Skipping unknown type '{workType}'")
                failed_count += 1
                continue

            # USE constructAPICall here - this is the key connection!
            # Debug: print payload for first item
            if created_count + failed_count == 0:
                print(f"Debug - First payload: {payload}")
            apiResult = constructAPICall(payload)

            # Check if the API call succeeded
            if apiResult:
                work_id = apiResult.get("work", {}).get("id", "Unknown ID")
                print(f"Created successfully! ID: {work_id}")
                created_count += 1
               #here is where i would add linking
            else:
                print(f"Failed to create {workType}")
                failed_count += 1

        #  error raised in Python when you try to access a key in dictrionary
        except KeyError as e:
            print(f"Missing required CSV field: {e}")
            failed_count += 1
        except Exception as e:
            print(f"Unexpected error: {e}")
            failed_count += 1


    # Print summary
    print(f"Successfully created: {created_count}")
    print(f"Failed: {failed_count}")
    print(f"Total processed: {len(items)}")


# i've now written most the code, and this is a good basis, i should be having two csvs, one for issues and one for tickets.  Issues come from Jira and Tickets come from zendesk
# some problems, different priorities/severities, also issues vs tickets have different payloads altogether, and I want to link some of the ticekts, so I think I need more functions

if __name__ == "__main__":
    # Check for command-line arguments
    if len(sys.argv) > 1 and sys.argv[1] == "--list-parts":
        # Just list parts and exit
        displayParts()
        exit(0)
    
    # Validate that PART_ID is set (required for both tickets and issues)
    if not DEVREV_PART_ID:
        print("ERROR: DEVREV_PART_ID environment variable is not set!")
        print("This is required for creating both tickets and issues.")
        print("\nAttempting to list your available parts...")
        displayParts()
        print("Please set DEVREV_PART_ID before running: export DEVREV_PART_ID='PROD-xxxxx'")
        exit(1)
    
    # BEFORE RUNNING:
    # 1. Set environment variables:
    #    export DEVREV_API_TOKEN="your-api-key-here"
    #    export DEVREV_PART_ID="PROD-xxxxx"  # REQUIRED: your actual Part/Product ID from DevRev
    #    export DEVREV_USER_ID="DEVU-xxxxx"  # optional, defaults to DEVU-1
    #    Note: PART_ID is required for both tickets and issues
    # 2. Prepare two CSV files: one for tickets and one for issues
    #    e.g. tickets.csv and issues.csv
    # 
    # To list available parts: python3 SaulsDevRevInterview.py --list-parts

    TICKETS_FILE = "tickets.csv"
    ISSUES_FILE = "issue.csv"

    try:
        print("\n *****Creating tickets ===")
        connectCSVtoDevRev(TICKETS_FILE)

        print("\n****Creating issues ===")
        connectCSVtoDevRev(ISSUES_FILE)

    except Exception as e:
        print(f"Migration failed: {str(e)}")
        exit(1)
