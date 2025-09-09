# JIRA Effort Reports Generator

A Python-based automation tool that generates comprehensive monthly effort reports by extracting and processing ticket data from Atlassian JIRA. The tool creates both CSV and Excel reports for team performance tracking and resource management.

## Overview

This project automates the generation of effort reports by:
- Extracting JIRA ticket data for multiple users within a specified time period
- Processing tickets concurrently for improved performance
- Generating detailed CSV reports with comprehensive ticket information
- Converting reports to Excel format for easy distribution and analysis

## Features

- **Concurrent Processing**: Uses ThreadPoolExecutor to process multiple users simultaneously
- **Flexible Date Range**: Configurable month and year for report generation
- **Comprehensive Data Collection**: Extracts 15+ fields per ticket including story points, business impact, and time tracking
- **Multiple Output Formats**: Generates both CSV and Excel reports
- **Data Validation**: Includes validation step before Excel conversion
- **Bulk User Processing**: Processes all users from a predefined list

## Data Fields Collected

The tool extracts the following information for each ticket:
- **User Information**: Assignee name and email, Reporter
- **Ticket Details**: Key, Issue type, Parent ticket, Summary
- **Time Tracking**: Created date, Updated date, Original estimate
- **Project Info**: Story points, Status, Business impact, JIRA project, Board name

## Prerequisites

- Python 3.10 or higher
- Access to JIRA instance
- JIRA API token with read permissions
- User IDs for team members to track

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd jira-reports
```

2. Set up Python environment (using pyenv):
```bash
pyenv virtualenv 3.10.0 effort
pyenv activate effort
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Configuration

1. **Environment Variables**: Create a `.env` file based on `.env.example`:
```env
# Jira instance URL
JIRA_URL=https://your-organization.atlassian.net

# API token for Jira access
TOKEN=your_jira_api_token_here

# Email address for Jira authentication
EMAIL_USER=your_email@example.com
```

2. **User Database**: Create a `users_db.csv` file with JIRA user IDs:
   - Format: Each row should contain user information with the JIRA ID in the second column
   - See `users_db.csv.example` for format reference
   - Note: Lines containing "jira" in the ID are automatically skipped

IMPORTANT: You may also copy the IDs from jira website ui SEARCH bar or jql query when you select a specific user.

## Usage

### Basic Usage

Run the main script with default settings (uses .env configuration):
```bash
python app.py
```

### Command Line Arguments

You can override configuration parameters using command line arguments:

```bash
# Specify year and month
python app.py --year 2024 --month 9

# Override JIRA URL
python app.py --year 2024 --month 12 --jira-url https://mycompany.atlassian.net

# Override authentication credentials
python app.py --token your_new_token --email user@company.com

# Combine multiple overrides
python app.py --year 2024 --month 3 --jira-url https://custom.atlassian.net --token new_token
```

### Available Command Line Options

- `--year`: Report year (overrides default/env setting)
- `--month`: Report month (1-12, overrides default/env setting)  
- `--jira-url`: JIRA instance URL (overrides JIRA_URL from .env)
- `--token`: API token (overrides TOKEN from .env)
- `--email`: Email address (overrides EMAIL_USER from .env)

**Note**: Command line arguments take precedence over .env file values and hardcoded defaults.

The script will:
1. Load user IDs from `users_db.csv`
2. Query JIRA API for tickets updated within the specified month
3. Process all users concurrently (max 10 workers)
4. Generate CSV file: `effort-report-{YEAR}-{MONTH}.csv`
5. Validate the CSV data
6. Convert to Excel: `effort-report-{YEAR}-{MONTH}.xlsx`

## Project Structure

```
jira-reports/
├── app.py                  # Main application script
├── utils/
│   ├── jira_api.py        # JIRA API integration
│   ├── csv.py             # CSV generation utilities
│   ├── excel.py           # Excel conversion utilities
│   └── general.py         # General helper functions
├── scripts/               # Additional utility scripts
├── users_db.csv          # User IDs database (create from example)
├── .env                  # Environment variables (create from example)
├── requirements.txt      # Python dependencies
└── README.md            # This file
```

## API Limitations

- Maximum 100 tickets per API request (configurable in `jira_api.py`)
- Requires valid authentication for JIRA instance
- Rate limiting may apply based on JIRA instance configuration

## Output Files

Generated reports include:
- **CSV File**: Raw data with all ticket fields, comma-separated
- **Excel File**: Formatted spreadsheet ready for distribution

Files are named using the pattern: `effort-report-{YEAR}-{MONTH}.{extension}`

## Troubleshooting

- **Authentication Errors**: Verify your JIRA token in `.env` file
- **Missing Users**: Check that user IDs in `users_db.csv` are valid
- **Empty Reports**: Verify the date range contains updated tickets
- **API Errors**: Check network connectivity and JIRA instance availability

## Notes

- The tool focuses on tickets **updated** within the specified month (not created)
- Business impact field extraction includes fallback for missing data
- All ticket keys and parent references are automatically converted to full JIRA URLs
- CSV validation runs before Excel conversion to ensure data integrity