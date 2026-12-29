"""helpers.py - input checking and formatting used by many files."""
from datetime import date

DAY_NAMES = ("Monday", "Tuesday", "Wednesday", "Thursday",
             "Friday", "Saturday", "Sunday")


def valid_id(student_id):
    """A student ID has 5 to 12 letters/numbers and at least one digit."""
    return (5 <= len(student_id) <= 12 and student_id.isalnum()
            and any(ch.isdigit() for ch in student_id))


def valid_class_code(code):
    """A class code has 3 to 12 letters/numbers, e.g. BERR1233."""
    return 3 <= len(code) <= 12 and code.isalnum()


def parse_date_text(text):
    """DD/MM/YYYY -> (year, month, day) tuple, or None if wrong."""
    try:
        day, month, year = map(int, text.strip().split("/"))
        date(year, month, day)                      # rejects 31/02 etc.
    except (ValueError, OverflowError):
        return None
    return (year, month, day) if 2000 <= year <= 2100 else None


def parse_time_text(text):
    """'8:00' or '14:30' -> 'HH:MM', or None if wrong."""
    try:
        hour, minute = map(int, text.strip().split(":"))
    except ValueError:
        return None
    if 0 <= hour <= 23 and 0 <= minute <= 59:
        return f"{hour:02d}:{minute:02d}"
    return None


def parse_day_text(text):
    """'mon' or 'Monday' -> 0 ... 'sun' -> 6, or None if wrong."""
    text = text.strip().lower()
    for number, name in enumerate(DAY_NAMES):
        if len(text) >= 3 and name.lower().startswith(text):
            return number
    return None


def show_date(date_tuple):
    """(year, month, day) -> DD/MM/YYYY."""
    year, month, day = date_tuple
    return f"{day:02d}/{month:02d}/{year}"
