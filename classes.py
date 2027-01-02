"""This code use to Manage classes, weekly timetable and class registration."""
from datetime import date


class ClassManager:
    """Everything about classes."""
    def __init__(self, storage, data):
        self.storage = storage
        self.data = data

    def get(self, code):
        """Get the class record, make an empty one if it is new."""
        # setdefault only creates the record if it is missing
        return self.data["classes"].setdefault(
            code, {"schedule": [], "students": {}})

    def exists(self, code):
        """True if the class code is already saved."""
        return code in self.data["classes"]

    def enrol(self, code, student_id, joined=None):
        """Add student into a class. First join date is kept."""
        joined = joined or date.today().isoformat()
        self.get(code)["students"].setdefault(student_id, joined)
        self.storage.save(self.data)

    def joined_on(self, code, student_id):
        """Return the date the student joined, or None."""
        record = self.data["classes"].get(code, {})
        return record.get("students", {}).get(student_id)

    def classes_of(self, student_id):
        """Sorted list of the classes this student joined."""
        return sorted(code for code, record in self.data["classes"].items()
                      if student_id in record["students"])

    def day_slots(self, day, codes=None):
        """Class times for one day as a list of tuples.codes is used to show only some classes."""
        slots = []
        # nested loop: every class, then every slot in it
        for code, record in self.data["classes"].items():
            if codes is not None and code not in codes:
                continue
            for slot in record["schedule"]:
                if slot["day"] == day:
                    slots.append((slot["start"], slot["end"], code,
                                  slot["venue"]))
        # tuples sort by start time first
        return sorted(slots)

    def find_clash(self, code, day, start, end, venue):
        """Check if same class or same room is used at the same time."""
        for other_start, other_end, other_code, other_venue in self.day_slots(day):
            # two times overlap if each one starts before the other ends
            overlap = start < other_end and other_start < end
            same_room = venue and venue == other_venue
            if overlap and (other_code == code or same_room):
                return f"{other_code} {other_start}-{other_end}"
        return None

    def student_clashes(self, student_id, code):
        """Find the student's classes that overlap with this class."""
        # use set so the class is not compared with itself
        mine = set(self.classes_of(student_id)) - {code}
        clashes = set()
        for slot in self.data["classes"].get(code, {}).get("schedule", []):
            for start, end, other, _venue in self.day_slots(slot["day"], mine):
                if slot["start"] < end and start < slot["end"]:
                    clashes.add(other)
        return sorted(clashes)

    def add_slot(self, code, **slot):
        """Add one class time. **slot takes day, start, end and venue."""
        self.get(code)["schedule"].append(slot)
        self.storage.save(self.data)

    def remove_slot(self, code, day, start):
        """Delete one class time. Return False if not found."""
        schedule = self.data["classes"].get(code, {}).get("schedule", [])
        for slot in schedule:
            if (slot["day"], slot["start"]) == (day, start):
                # list remove() method
                schedule.remove(slot)
                self.storage.save(self.data)
                return True
        return False

    def upgrade_old_data(self):
        """Old data has no classes, so build them from attendance."""
        # skip if already have classes or nothing to convert
        if self.data["classes"] or not self.data["attendance"]:
            return
        for session, record in sorted(self.data["attendance"].items()):
            # session key looks like "date code",so we are splitting it
            day, code = session.split(" ", 1)
            for student_id in record.get("present", []):
                info = self.data["students"].get(student_id, {})
                registered = info.get("registered", day)
                self.get(code)["students"].setdefault(
                    student_id, min(registered, day))
        self.storage.save(self.data)
