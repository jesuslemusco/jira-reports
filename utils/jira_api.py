import os
import requests
from dotenv import load_dotenv

load_dotenv()

def get_user_info_by_date(user_id, query):
    """Retrieve raw data from the API for a given user ID."""
    print(f"[INFO] Getting raw data for user: {user_id}")
    jql = f'{query} AND assignee in ("{user_id}") order by created DESC'
    json_payload = {
        "jql": jql,
        "maxResults": 100
    }
    token = os.getenv("TOKEN")
    jira_url = os.getenv("JIRA_URL")
    email_user = os.getenv("EMAIL_USER")
    auth = (email_user, token)
    url = f"{jira_url}/rest/api/3/search"
    response = requests.post(url, json=json_payload, auth=auth, headers={"Content-Type": "application/json"})
    if response.status_code != 200:
        print(f"[ERROR] Failed to get raw data for {user_id}. Status code: {response.status_code}")
        return None
    return response.json()