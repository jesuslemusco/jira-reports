import os
import csv
import json
import datetime
import subprocess
import requests
import sys
import argparse
from dotenv import load_dotenv
from concurrent.futures import ThreadPoolExecutor


from utils.csv import *
from utils.excel import *
from utils.jira_api import *
from utils.general import *

def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(description='Generate JIRA reports')
    parser.add_argument('--year', type=int, help='Report year (overrides .env)')
    parser.add_argument('--month', type=int, choices=range(1, 13), help='Report month (1-12, overrides .env)')
    parser.add_argument('--jira-url', help='JIRA URL (overrides .env)')
    parser.add_argument('--token', help='API token (overrides .env)')
    parser.add_argument('--email', help='Email address (overrides .env)')
    return parser.parse_args()

# Parse command line arguments
args = parse_arguments()

# Load environment variables from .env
print("[INFO] Reading variables from .env file")
load_dotenv()

# Get JIRA URL from environment or command line
JIRA_URL = args.jira_url or os.getenv("JIRA_URL")

# Override environment variables with command line arguments if provided
if args.token:
    os.environ["TOKEN"] = args.token
if args.email:
    os.environ["EMAIL_USER"] = args.email

# Set global variables
print("[INFO] Setting global variables.")
REPORT_MONTH = args.month if args.month else int("07")  # Can now accept "09", "10", "11" etc. with leading zeros
REPORT_YEAR = args.year if args.year else 2025
general_file_name = f"effort-report-{REPORT_YEAR}-{REPORT_MONTH}"
csv_file_name = f"{general_file_name}.csv"
csv_file_excel = f"{general_file_name}.xlsx"

# getting exact dates
dates_dict = get_month_date_range(REPORT_YEAR, REPORT_MONTH)
print(f"[INFO] Start date: {dates_dict['start_date']}, End Date: {dates_dict['end_date']}")

# Choose your JQL query
query_x_weeks_before = 'updated >= -2w'
query_x_dates = (
    f'updated >= "{dates_dict["start_date"]}" '
    f'AND updated <= "{dates_dict["end_date"]}"'
)
QUERY = query_x_dates

# Define needed columns (order matters)
needed_objects = [
    "assigne",
    "assigne_email",
    "reporter",
    "key",
    "issuetype",
    "parent",
    "story_points",
    "status",
    "summary",
    "updated",
    "created",
    "original_stimate",
    "business_impact",
    "jira_project",
    "board_name"
]

# Read JIRA user IDs from users_db.csv (extract second column and ignore lines containing "jira")
print("[INFO] Assigning JIRA ids")
jira_users_id = []
with open("users_db.csv", newline='', encoding="utf-8") as csvfile:
    reader = csv.reader(csvfile)
    for row in reader:
        if len(row) > 1 and "jira" not in row[1].lower():
            jira_users_id.append(row[1].strip())


def total_tasks(raw_data):
    """Log the total amount of tasks."""
    total = raw_data.get("total", 0)
    total_loop = total - 1
    print(f"[INFO] Getting the total amount of tickets: {total}")
    return total_loop

def process_field(value, key):
    """Process a field value (e.g., replacing commas or prepending URLs)."""
    if value is None:
        value = ""
    else:
        value = str(value)
    if key in ["summary", "business_impact", "jira_project"]:
        value = value.replace(",", " ")
    if key in ["key", "parent"] and value:
        value = f"{JIRA_URL}/browse/{value}"
    return value

def get_csv_rows_from_raw_data(raw_data):
    """Extract CSV rows (as lists) from the raw JSON data."""
    rows = []
    issues = raw_data.get("issues", [])
    if not issues:
        return rows

    # Log the report generation for this user using the first issue's assignee email
    first_issue = issues[0]
    assignee = first_issue.get("fields", {}).get("assignee", {})
    assignee_email = assignee.get("emailAddress", "unknown")
    print(f" === [INFO] Generating report for user: {assignee_email} === ")

    for issue in issues:
        fields = issue.get("fields", {})
        issue_data = {
            "key": issue.get("key", ""),
            "issuetype": fields.get("issuetype", {}).get("name", ""),
            "parent": fields.get("parent", {}).get("key", ""),
            "assigne": fields.get("assignee", {}).get("displayName", ""),
            "assigne_email": fields.get("assignee", {}).get("emailAddress", ""),
            "reporter": fields.get("reporter", {}).get("displayName", ""),
            "summary": fields.get("summary", ""),
            "created": fields.get("created", ""),
            "updated": fields.get("updated", ""),
            "status": fields.get("status", {}).get("name", ""),
            "story_points": fields.get("customfield_10004", ""),
            "original_stimate": fields.get("timetracking", {}).get("originalEstimate", ""),
            "business_impact": "No business impact provided.",
            "jira_project": fields.get("project", {}).get("name", ""),
            "board_name": fields.get("project", {}).get("key", "")
        }
        # Attempt to extract the business impact from nested content
        customfield = fields.get("customfield_15408")
        if customfield and isinstance(customfield, dict):
            try:
                content_list = customfield.get("content", [])
                if content_list and isinstance(content_list, list):
                    first_content = content_list[0]
                    if "content" in first_content and first_content["content"]:
                        issue_data["business_impact"] = first_content["content"][0].get("text", "No business impact provided.")
            except Exception:
                pass

        row = []
        for key in needed_objects:
            row.append(process_field(issue_data.get(key, ""), key))
        rows.append(row)
    return rows

def process_user(user_id):
    """Process a single user's data and return a list of CSV rows."""
    raw_data = get_user_info_by_date(user_id, QUERY)
    if raw_data is None:
        return []
    total_tasks(raw_data)  # Logging purposes
    return get_csv_rows_from_raw_data(raw_data)

def adding_user_data_to_csv_file(csv_file_name):
    """Process all users concurrently using threads and append their data to the CSV file."""
    print("[INFO] Adding users data to CSV file")
    all_rows = []
    # Use a thread pool to process each user concurrently
    with ThreadPoolExecutor(max_workers=10) as executor:
        # other way to collect futures without list coprehensions
        # futures = []
        # for user_id in jira_users_id:
        #     future = executor.submit(process_user, user_id)
        #     futures.append(future)
        futures = {executor.submit(process_user, user_id): user_id for user_id in jira_users_id}
        for future in futures:
            user_rows = future.result()
            if user_rows:
                all_rows.extend(user_rows)
    # Append all collected rows to the CSV file
    with open(csv_file_name, "a", newline='', encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        for row in all_rows:
            writer.writerow(row)

def main():
    # Generate the CSV file if it does not already exist
    if os.path.exists(csv_file_name):
        print(f"[INFO] {csv_file_name} already exists.")
    else:
        print(f"[INFO] Generating CSV {csv_file_name}.")
        generate_csv_file(csv_file_name, needed_objects)
        adding_user_data_to_csv_file(csv_file_name)
    
    # Validate the CSV file if the validation script exists
    validate_csv_file(file=csv_file_name)
    
    # Generate the Excel file
    generate_excel_file(general_file_name, csv_file_name)

if __name__ == "__main__":
    main()
