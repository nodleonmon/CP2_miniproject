"""This is input checking and formatting used by many files."""
from datetime import date

# Tuple of weekday names.
DAY_NAMES = ("Monday", "Tuesday", "Wednesday", "Thursday",
             "Friday", "Saturday", "Sunday")


def valid_id(student_id):
    """We set A student ID has 5 to 12 letters/numbers and at least one digit."""
    return (5 <= len(student_id) <= 12 and student_id.isalnum()
            and any(ch.isdigit() for ch in student_id))


def valid_class_code(code):
    """We set a class code has 3 to 12 letters/numbers."""
    return 3 <= len(code) <= 12 and code.isalnum()


def parse_date_text(text):
    """DD/MM/YYYY -> (year, month, day) tuple, or None if wrong."""
    try:
        day, month, year = map(int, text.strip().split("/"))
        # Give error for invalid dates like 31/02 etc.
        date(year, month, day)                      
    except (ValueError, OverflowError):
        return None
    # Used to only accept a year range of 2000-2100
    return (year, month, day) if 2000 <= year <= 2100 else None


def parse_time_text(text):
    """'Change time to 'HH:MM', if wrong return None."""
    try:
        hour, minute = map(int, text.strip().split(":"))
    except ValueError:
        return None
    # Used to check hour and minute ranges are valid.
    if 0 <= hour <= 23 and 0 <= minute <= 59:
        return f"{hour:02d}:{minute:02d}"
    return None


def parse_day_text(text):
    """Change day name into number, or None if wrong. 0=Monday, 6=Sunday. """
    text = text.strip().lower()
    for number, name in enumerate(DAY_NAMES):
        if len(text) >= 3 and name.lower().startswith(text):
            return number
    return None


def show_date(date_tuple):
    """Change (year, month, day) tuple into DD/MM/YYYY string."""
    year, month, day = date_tuple
    return f"{day:02d}/{month:02d}/{year}"
