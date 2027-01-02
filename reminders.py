"""this one is for assignment reminders and calendar colours."""
import calendar
from datetime import date

from helpers import show_date

"""Number of days left"""
RED_DAYS = 3
YELLOW_DAYS = 7


class ReminderManager:
    """Add, list and remove assignment reminders."""
    def __init__(self, storage, data):
        self.storage = storage
        self.data = data

    def add(self, student_id, due, **details):
        """Save a new reminder for this student."""
        reminder = {"due": list(due), **details}
        self.data["reminders"].setdefault(student_id, []).append(reminder)
        self.storage.save(self.data)

    def get_all(self, student_id):
        """Sorted list of (due_tuple, course, title)."""
        return sorted((tuple(r["due"]), r["course"], r["title"])
                      for r in self.data["reminders"].get(student_id, []))

    def remove(self, student_id, number):
        """Remove the reminder shown with this number."""
        items = self.get_all(student_id)
        if not 1 <= number <= len(items):
            return False
        due, course, title = items[number - 1]
        saved = self.data["reminders"][student_id]
        saved.remove({"due": list(due), "course": course, "title": title})
        self.storage.save(self.data)
        return True

    @staticmethod
    def days_left(due):
        """Due date"""
        return (date(*due) - date.today()).days

    def status(self, due):
        """Return (label, colour) for how near the due date is."""
        left = self.days_left(due)
        if left < 0:
            return "OVERDUE", "gray"
        elif left <= RED_DAYS:
            return "RED", "red"
        elif left <= YELLOW_DAYS:
            return "YELLOW", "yellow"
        else:
            return "UPCOMING", "light blue"

    def alert_text(self, student_id):
        """Warning message shown in the student menu."""
        items = self.get_all(student_id)
        urgent = [item for item in items
                  if self.status(item[0])[0] in ("RED", "YELLOW")]
        if not urgent:
            return ""
        dates = tuple(item[0] for item in urgent)    # tuple of date tuples
        return (f"ALERT: {len(urgent)} assignment(s) due soon. Nearest "
                f"{show_date(dates[0])} ({dates.count(dates[0])} due)")

    def month_colours(self, student_id, year, month):
        """Calendar weeks and a {day: colour} dictionary."""
        colours = {}
        for due, _course, _title in self.get_all(student_id):
            if due[:2] == (year, month):             # tuple slicing
                colours.setdefault(due[2], self.status(due)[1])
        return calendar.monthcalendar(year, month), colours
