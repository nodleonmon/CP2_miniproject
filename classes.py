"""
classes.py - classes, weekly timetable and class registration.

data["classes"] looks like this:
{"BERR1233": {"schedule": [{"day": 0, "start": "08:00",
                            "end": "10:00", "venue": "BK1"}],
              "students": {"B032310123": "2026-12-29"}}}   <- date joined
"""
from datetime import date


class ClassManager:
    def __init__(self, storage, data):
        self.storage = storage
        self.data = data

    # ---------- classes and registration ----------
    def get(self, code):
        """Return the class record, creating an empty one if needed."""
        return self.data["classes"].setdefault(
            code, {"schedule": [], "students": {}})

    def exists(self, code):
        return code in self.data["classes"]

    def enrol(self, code, student_id, joined=None):
        """Register a student to a class. The first join date is kept."""
        joined = joined or date.today().isoformat()
        self.get(code)["students"].setdefault(student_id, joined)
        self.storage.save(self.data)

    def joined_on(self, code, student_id):
        """Date the student joined the class, or None."""
        record = self.data["classes"].get(code, {})
        return record.get("students", {}).get(student_id)

    def classes_of(self, student_id):
        return sorted(code for code, record in self.data["classes"].items()
                      if student_id in record["students"])

    # ---------- timetable ----------
    def day_slots(self, day, codes=None):
        """
        Classes on one weekday (0 = Monday) as a list of tuples
        (start, end, code, venue), sorted by start time.
        codes limits the list, e.g. to one student's classes.
        """
        slots = []
        for code, record in self.data["classes"].items():
            if codes is not None and code not in codes:
                continue
            for slot in record["schedule"]:          # nested loop
                if slot["day"] == day:
                    slots.append((slot["start"], slot["end"], code,
                                  slot["venue"]))
        return sorted(slots)

    def find_clash(self, code, day, start, end, venue):
        """Same class or same room at an overlapping time."""
        for other_start, other_end, other_code, other_venue in self.day_slots(day):
            overlap = start < other_end and other_start < end
            same_room = venue and venue == other_venue
            if overlap and (other_code == code or same_room):
                return f"{other_code} {other_start}-{other_end}"
        return None

    def student_clashes(self, student_id, code):
        """Names of the student's classes that overlap with class `code`."""
        mine = set(self.classes_of(student_id)) - {code}
        clashes = set()
        for slot in self.data["classes"].get(code, {}).get("schedule", []):
            for start, end, other, _venue in self.day_slots(slot["day"], mine):
                if slot["start"] < end and start < slot["end"]:
                    clashes.add(other)
        return sorted(clashes)

    def add_slot(self, code, **slot):
        """**slot holds day, start, end and venue."""
        self.get(code)["schedule"].append(slot)
        self.storage.save(self.data)

    def remove_slot(self, code, day, start):
        schedule = self.data["classes"].get(code, {}).get("schedule", [])
        for slot in schedule:
            if (slot["day"], slot["start"]) == (day, start):
                schedule.remove(slot)
                self.storage.save(self.data)
                return True
        return False

    # ---------- old data ----------
    def upgrade_old_data(self):
        """The old version had no classes: build them from past attendance."""
        if self.data["classes"] or not self.data["attendance"]:
            return
        for session, record in sorted(self.data["attendance"].items()):
            day, code = session.split(" ", 1)
            for student_id in record.get("present", []):
                info = self.data["students"].get(student_id, {})
                registered = info.get("registered", day)
                self.get(code)["students"].setdefault(
                    student_id, min(registered, day))
        self.storage.save(self.data)
