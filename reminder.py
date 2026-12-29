"""reminder.py - student side: assignment reminders (similar to ulearn)."""
import calendar
from datetime import date

from helpers import show_date

# Days left that turn a reminder red or yellow
RED_DAYS = 3
YELLOW_DAYS = 7


class ReminderManager:
    def __init__(self, storage, data):
        self.storage = storage
        self.data = data

    def add(self, student_id, due, **details):
        """due is a tuple (year, month, day). **details: course, title."""
        reminder = {"due": list(due), **details}     # JSON has no tuple type
        self.data["reminders"].setdefault(student_id, []).append(reminder)
        self.storage.save(self.data)

    def get_all(self, student_id):
        """List of (due_tuple, course, title), nearest date first."""
        items = []
        for r in self.data["reminders"].get(student_id, []):
            items.append((tuple(r["due"]), r["course"], r["title"]))
        items.sort()                 # tuples sort by year, month, then day
        return items

    def remove(self, student_id, number):
        """Remove the reminder shown with this number (assignment submitted)."""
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
        return (date(*due) - date.today()).days

    def status(self, due):
        """Return (label, colour) according to how near the due date is."""
        left = self.days_left(due)
        if left < 0:
            return "OVERDUE", "gray"
        elif left <= RED_DAYS:
            return "RED", "red"
        elif left <= YELLOW_DAYS:
            return "YELLOW", "yellow"
        else:
            return "UPCOMING", "light blue"

    def show(self, student_id):
        items = self.get_all(student_id)
        if not items:
            print("\nNo assignments. Add one first.")
            return
        print(f"\n{'No':<4}{'Due date':<12}{'Course':<11}"
              f"{'Assignment':<25}{'Days':>5}  Status")
        print("-" * 68)
        for number, (due, course, title) in enumerate(items, start=1):
            label = self.status(due)[0]
            print(f"{number:<4}{show_date(due):<12}{course:<11.10}"
                  f"{title:<25.24}{self.days_left(due):>5}  {label}")
        dates = tuple(item[0] for item in items)     # tuple of date tuples
        first = dates[0]
        print(f"Nearest date {show_date(first)}: "
              f"{dates.count(first)} assignment(s)")   # tuple method: count()

    def alert(self, student_id):
        """Pop-up style warning for assignments that are near."""
        for due, course, title in self.get_all(student_id):
            label = self.status(due)[0]
            if label in ("RED", "YELLOW"):
                print(f"  [{label}] {course} - {title}: "
                      f"{self.days_left(due)} day(s) left!")

    def month_colours(self, student_id, year, month):
        """
        Build the calendar: a list of weeks and a dictionary {day: colour}.
        If one day has several assignments, the first colour is kept
        (they share the same date, so they share the same colour).
        """
        colours = {}
        for due, _course, _title in self.get_all(student_id):
            if due[:2] == (year, month):             # tuple slicing
                colours.setdefault(due[2], self.status(due)[1])
        return calendar.monthcalendar(year, month), colours
