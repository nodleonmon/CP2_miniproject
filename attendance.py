
""" This attendance file is for student registration, attendance and statistics.
We set it so the code will:
 Make it when any new student start to join a class,The student's attendance starts on the day they join the class.
 Session of the class that they miss out will not be counted as absent
 On that first day they joined.It will make the code show their name as NEW (green).
If they were not marked present on that day, it is also not counted as an absent. """

from datetime import date
from helpers import valid_id

class AttendanceManager:  
    """This code related to everything about students and their attendance"""
    def __init__(self, storage, data, classes):
        self.storage = storage
        self.data = data
        self.classes = classes

    def is_registered(self, student_id): 
        """It will be true when student ID is saved in the data."""
        return student_id in self.data["students"]

    def name_of(self, student_id): 
        """Code will get the student name or (no name)"""
        return self.data["students"].get(student_id, {}).get("name", "(no name)")

    def register(self, student_id, **details):  
        """This is use when there is a student need to be add or update."""
        record = dict(self.data["students"].get(
            student_id,
            {"name": "(no name)", "registered": date.today().isoformat()}))
        for key, value in details.items():
            if value:   # empty answers will be ignored
                record[key] = value
        self.data["students"][student_id] = record
        self.storage.save(self.data)

    def take_attendance(self, *student_ids, class_code="GENERAL", names=None):
        """ ###to be edited
        *student_ids : any number of IDs. New students are registered
        and added to the class automatically.
        Returns (session, present_list, new_list).
        """
        names = names or {}
        session = f"{date.today().isoformat()} {class_code}"
        record = self.data["attendance"].setdefault(
            session, {"present": [], "new": []})
        present, new_students = [], []

        for student_id in student_ids:
            student_id = student_id.strip().upper()
            if not valid_id(student_id) or student_id in record["present"]:
                continue
            if not self.is_registered(student_id):
                self.register(student_id, name=names.get(student_id))
                record["new"].append(student_id)
                new_students.append(student_id)
            self.classes.enrol(class_code, student_id)
            record["present"].append(student_id)
            present.append(student_id)

        record["present"].sort()
        record["new"].sort()
        self.storage.save(self.data)
        return session, present, new_students

    def today_sessions(self):
        today = date.today().isoformat()
        return [(key, record) for key, record
                in sorted(self.data["attendance"].items())
                if key.startswith(today)]

    # ---------- statistics ----------
    def is_new(self, student_id, session):
        """True when the session is on the day the student joined."""
        day, code = session.split(" ", 1)
        return self.classes.joined_on(code, student_id) == day

    def counts(self, student_id, session):
        """Should this session be counted for this student?"""
        day, code = session.split(" ", 1)
        if student_id in self.data["attendance"][session]["present"]:
            return True
        joined = self.classes.joined_on(code, student_id)
        return joined is not None and day > joined

    def stats(self, student_id, code, until=None): #Return present or absent for one class
        results = []                            # one True/False per session
        for session, record in sorted(self.data["attendance"].items()):
            if session.split(" ", 1)[1] != code:
                continue
            if until and session > until:
                break
            if self.counts(student_id, session):
                results.append(student_id in record["present"])
        return results.count(True), results.count(False)

    def session_students(self, session):
        """Everyone to show for a session: present plus class members."""
        day, code = session.split(" ", 1)
        present = self.data["attendance"][session]["present"]
        members = self.data["classes"].get(code, {}).get("students", {})
        expected = [sid for sid, joined in members.items() if joined <= day]
        # present students first, then the others
        return sorted(present) + sorted(set(expected) - set(present))
