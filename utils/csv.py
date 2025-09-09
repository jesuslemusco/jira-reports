import os
import csv

def generate_csv_file(csv_file_name, needed_objects):
    """Generate an empty CSV file with header."""
    print("- Generating empty CSV file and adding needed columns")
    with open(csv_file_name, "w", newline='', encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(needed_objects)

def validate_csv_file(file, delimiter=","):
    """
    Validate that a CSV file has a consistent number of columns in every row and no empty lines.
    
    Parameters:
        file (str): Path to the CSV file.
        delimiter (str): The delimiter used in the CSV file (default is comma).
        
    Returns:
        int: 0 if valid, 1 if errors are detected.
    """
    # Check if file exists
    if not os.path.isfile(file):
        print(f"File not found: {file}")
        return 1

    with open(file, newline='', encoding='utf-8') as csvfile:
        reader = csv.reader(csvfile, delimiter=delimiter)
        
        try:
            header = next(reader)
        except StopIteration:
            print("The file is empty.")
            return 1

        expected_columns = len(header)
        print(f"Expected number of columns: {expected_columns}")

        # Flags to track errors
        inconsistent = False
        empty_line = False
        
        # Process each line in the CSV (starting from line 2)
        line_number = 2
        for row in reader:
            # Check for an empty line: either the row is empty or contains only whitespace
            if not row or (len(row) == 1 and row[0].strip() == ""):
                print(f"Blank line at line {line_number}")
                empty_line = True
            # Check if row has an inconsistent number of columns
            elif len(row) != expected_columns:
                print(f"Line {line_number} has {len(row)} columns, expected {expected_columns}")
                inconsistent = True
            line_number += 1

        # Print summary messages and return an exit code
        if empty_line or inconsistent:
            if empty_line:
                print("CSV file contains empty lines.")
            if inconsistent:
                print("CSV file has inconsistent column counts.")
            return 1
        else:
            print("CSV file is valid with consistent columns and no empty lines.")
            return 0
