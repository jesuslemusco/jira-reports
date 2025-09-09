import calendar

def get_month_date_range(year: int, month: int) -> dict:
    """
    Return the start and end dates of a given month.

    Args:
        year (int):  Four-digit year, e.g. 2025.
        month (int): Month number (1–12).

    Returns:
        dict: {
            'start_date': 'YYYY-MM-01',
            'end_date':   'YYYY-MM-DD'  # last day of the month
        }
    """
    # Format the first day
    start_date = f"{year:04d}-{month:02d}-01"

    # Find the last day of the month
    last_day = calendar.monthrange(year, month)[1]
    end_date = f"{year:04d}-{month:02d}-{last_day:02d}"

    return {'start_date': start_date, 'end_date': end_date}
