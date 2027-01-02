"""This code is for All the lecturer functions."""

from auth import MIN_LENGTH
from helpers import (DAY_NAMES, parse_day_text, parse_time_text,
                     valid_class_code, valid_id)


def create_password(drawing, auth):
    """Ask for a new password twice. Return True if saved."""
    first = drawing.prompt_password(
        "New Password", f"Create lecturer password ({MIN_LENGTH}+ characters):")
    if first is None or len(first) < MIN_LENGTH:
        return False
    if first != drawing.prompt_password("Confirm", "Type the password again:"):
        return False
    auth.set_password(first)
    return True


def login(drawing, auth):
    """First time creates a password, after that 3 tries only."""
    if not auth.has_password():
        return create_password(drawing, auth)
    # for loop gives 3 tries
    for attempt in range(3):
        password = drawing.prompt_password(
            "Lecturer Login", f"Password ({3 - attempt} tries left):")
        if password is None:
            return False
        if auth.check(password):
            return True
    return False


def ask_class_code(drawing, prompt="Enter class code (e.g. BERR####):"):
    """Ask until a valid class code is typed, None if cancelled."""
    while True:
        value = drawing.prompt_text("Class Code", prompt)
        if not value:
            return None
        if valid_class_code(value.upper()):
            return value.upper()
        prompt = "Use 3-12 letters/numbers, e.g. BERR####:"


def register_student_menu(drawing, attendance, classes):
    """Fill in ID, name and class, then save the student."""
    # keep the typed details until Save is chosen
    draft = {"id": "", "name": "", "code": ""}
    note = ""
    options = [
        ("Enter Student ID", "e.g. B########"),
        ("Enter Student Name", "Optional full name"),
        ("Enter Class Code", "Optional: add to a class"),
        ("Save Registration", "Store in data"),
        ("Back", "Return to Lecturer menu"),
    ]
    while True:
        stats = (f"ID: {draft['id'] or '-'}   |   Name: {draft['name'] or '-'}"
                 f"   |   Class: {draft['code'] or '-'}")
        choice = drawing.wait_for_menu_choice(
            "REGISTER STUDENT", options, stats_text=stats, esc_choice=5,
            header_colour="#1D4ED8", status_note=note)
        # if / elif for each menu option
        if choice == 1:
            value = drawing.prompt_text("Student ID", "Enter Student ID:")
            if value and valid_id(value.upper()):
                draft["id"] = value.upper()
                note = ""
            elif value is not None:
                note = "Invalid ID (5-12 letters/numbers, at least 1 digit)."
        elif choice == 2:
            draft["name"] = drawing.prompt_text("Name", "Student name:") or ""
        elif choice == 3:
            draft["code"] = ask_class_code(drawing) or ""
        elif choice == 4:
            if not draft["id"]:
                note = "Please enter a valid Student ID first."
                continue
            attendance.register(draft["id"], name=draft["name"])
            if draft["code"]:
                classes.enrol(draft["code"], draft["id"])
            note = f"Saved {draft['id']}!"
            # clear the form but keep the class for the next student
            draft = {"id": "", "name": "", "code": draft["code"]}
        else:
            return


def record_class_menu(drawing, attendance):
    """Key in student IDs one by one, then show today's attendance."""
    class_code = ask_class_code(drawing)
    if class_code is None:
        return
    ids, names = [], {}
    message = ""
    # keep taking IDs until blank or DONE
    while True:
        value = drawing.prompt_text(
            "Student ID", f"{message}Class {class_code} - Entry #{len(ids) + 1}"
            "\nStudent ID (blank/Cancel/DONE to finish):")
        if not value or value.upper() == "DONE":
            break
        student_id = value.upper()
        # check for wrong or repeated ID
        if not valid_id(student_id):
            message = f"Invalid ID: {student_id}\n"
        elif student_id in ids:
            message = f"Already entered: {student_id}\n"
        else:
            ids.append(student_id)
            message = f"Added {student_id}\n"
            if not attendance.is_registered(student_id):
                names[student_id] = drawing.prompt_text(
                    "New Student",
                    f"{student_id} is new. Name (blank to skip):")
                message = f"NEW STUDENT registered: {student_id}\n"
    if ids:
        # * unpacks the list into separate arguments
        attendance.take_attendance(*ids, class_code=class_code, names=names)
    drawing.today_attendance_view(attendance)


def add_slot(drawing, classes):
    """Add a class time and return a message for the menu."""
    code = ask_class_code(drawing)
    if code is None:
        return ""
    day = parse_day_text(drawing.prompt_text("Day", "Day (e.g. Mon):") or "")
    start = parse_time_text(
        drawing.prompt_text("Start", "Start time, 24-hour (e.g. 08:00):") or "")
    end = parse_time_text(
        drawing.prompt_text("End", "End time, 24-hour (e.g. 10:00):") or "")
    # end time must be later than start time
    if day is None or start is None or end is None or end <= start:
        return "Not saved: check the day and times."
    venue = (drawing.prompt_text("Venue", "Venue (optional):") or "").upper()
    clash = classes.find_clash(code, day, start, end, venue)
    if clash:
        return f"Not saved: clashes with {clash}"
    classes.add_slot(code, day=day, start=start, end=end, venue=venue)
    return f"Added {code} on {DAY_NAMES[day]} {start}-{end}"


def remove_slot(drawing, classes):
    """Remove a class time using its day and start time."""
    code = ask_class_code(drawing)
    if code is None:
        return ""
    day = parse_day_text(drawing.prompt_text("Day", "Day (e.g. Mon):") or "")
    start = parse_time_text(
        drawing.prompt_text("Start", "Start time (e.g. 08:00):") or "")
    return "Removed." if classes.remove_slot(code, day, start) else "Not found."


def timetable_menu(drawing, classes):
    """Menu to add, remove and view class times."""
    note = ""
    options = [
        ("Add class time", "Day, time and venue"),
        ("Remove class time", "Delete one slot"),
        ("View timetable", "Day by day"),
        ("Back", "Return to Lecturer menu"),
    ]
    while True:
        codes = ", ".join(sorted(classes.data["classes"])) or "none"
        choice = drawing.wait_for_menu_choice(
            "CLASS TIMETABLE", options, stats_text=f"Classes: {codes}"[:80],
            esc_choice=4, header_colour="#7C3AED", status_note=note)
        if choice == 1:
            note = add_slot(drawing, classes)
        elif choice == 2:
            note = remove_slot(drawing, classes)
        elif choice == 3:
            drawing.schedule_view("CLASS TIMETABLE", classes)
        else:
            return


def lecturer_menu(drawing, attendance, classes, auth):
    """Main menu for the lecturer after login."""
    if not login(drawing, auth):
        return
    options = [
        ("Take attendance", "Enter student IDs"),
        ("Register student", "Add or update a student"),
        ("List all students", "Registered students"),
        ("Attendance records", "Every class session"),
        ("Class timetable", "Daily class schedule"),
        ("Change password", "Lecturer password"),
        ("Back", "Log out"),
    ]
    note = ""
    while True:
        choice = drawing.wait_for_menu_choice(
            "LECTURER MENU", options, esc_choice=7, header_colour="#1E3A8A",
            status_note=note)
        note = ""
        if choice == 1:
            record_class_menu(drawing, attendance)
        elif choice == 2:
            register_student_menu(drawing, attendance, classes)
        elif choice == 3:
            drawing.students_view(attendance.data["students"])
        elif choice == 4:
            drawing.sessions_view(attendance)
        elif choice == 5:
            timetable_menu(drawing, classes)
        elif choice == 6:
            saved = create_password(drawing, auth)
            note = "Password changed." if saved else "Password not changed."
        else:
            return
