"""All the student functions."""
from datetime import date

from helpers import parse_date_text, show_date, valid_id


def select_student(drawing, last_id):
    """Choose a student ID, or None to go back."""
    note = ""
    while True:
        options = [
            ("Enter Student ID", "Type your ID"),
            ("Use Last Student ID", last_id or "No previous ID"),
            ("Back", "Return to main menu"),
        ]
        choice = drawing.wait_for_menu_choice(
            "STUDENT LOGIN", options, esc_choice=3, header_colour="#0F766E",
            status_note=note)
        if choice == 1:
            value = drawing.prompt_text("Student ID", "Enter your Student ID:")
            if value and valid_id(value.upper()):
                return value.upper()
            note = "Invalid ID. Use 5-12 letters/numbers with a digit."
        elif choice == 2 and last_id:
            return last_id
        elif choice == 3:
            return None


def register_to_class(drawing, attendance, classes, student_id):
    """Student joins a class. Return a message."""
    # set difference: classes the student has not joined
    available = sorted(set(classes.data["classes"])
                       - set(classes.classes_of(student_id)))
    if not available:
        return "There are no other classes to join."
    value = drawing.prompt_text(
        "Register to Class",
        f"Available: {', '.join(available)}\nEnter class code:")
    if value is None:
        return ""
    code = value.upper()
    if code not in available:
        return f"{code} is not in the list of available classes."
    # first time user, register the name first
    if not attendance.is_registered(student_id):
        name = drawing.prompt_text("Your Name", "Enter your name:")
        attendance.register(student_id, name=name)
    # warn the student if the class time overlaps
    clashes = classes.student_clashes(student_id, code)
    classes.enrol(code, student_id)
    if clashes:
        return f"Joined {code}. Time clash with {', '.join(clashes)}!"
    return f"Joined {code}."


def add_assignment_menu(drawing, reminders, student_id):
    """Fill in course, title and due date, then save."""
    # keep the typed details until Save is chosen
    draft = {"course": "", "title": "", "due": None}
    note = ""
    options = [
        ("Enter Course Code", "e.g. BLHW####"),
        ("Enter Assignment Title", "e.g. Lab 2 Report"),
        ("Enter Due Date", "DD/MM/YYYY"),
        ("Save Reminder", "Store the reminder"),
        ("Cancel / Back", "Return to Student menu"),
    ]
    while True:
        due = show_date(draft["due"]) if draft["due"] else "-"
        stats = f"Course: {draft['course'] or '-'}   |   Due: {due}"
        choice = drawing.wait_for_menu_choice(
            "ADD ASSIGNMENT", options, stats_text=stats, esc_choice=5,
            header_colour="#0D9488", status_note=note)
        if choice == 1:
            value = drawing.prompt_text("Course", "Enter course code:")
            draft["course"] = (value or draft["course"]).upper()
        elif choice == 2:
            value = drawing.prompt_text("Title", "Enter assignment title:")
            draft["title"] = value or draft["title"]
            note = f"Title: {draft['title']}"
        elif choice == 3:
            value = drawing.prompt_text("Due Date", "Due date (DD/MM/YYYY):")
            if value is None:
                continue
            # keep the old date if the new one is invalid
            draft["due"] = parse_date_text(value) or draft["due"]
            note = "" if parse_date_text(value) else "Invalid date."
        elif choice == 4:
            if not (draft["course"] and draft["title"] and draft["due"]):
                note = "Fill in course, title and due date first."
                continue
            reminders.add(student_id, draft["due"], course=draft["course"],
                          title=draft["title"])
            return
        else:
            return


def colour_calendar(drawing, reminders, student_id):
    """Ask for the month and show the calendar. Return an error message, or empty text.  """

    text = drawing.prompt_text("Month", "Month as MM/YYYY (cancel = this month):")
    today = date.today()
    try:
        # use this month if the user leaves it empty
        month, year = (map(int, text.split("/")) if text
                       else (today.month, today.year))
        if not (1 <= month <= 12 and 2000 <= year <= 2100):
            raise ValueError
    except ValueError:
        return "Invalid month. Example: 01/2027"
    weeks, colours = reminders.month_colours(student_id, year, month)
    drawing.calendar_view(weeks, colours, year, month, student_id=student_id)
    return ""


def submit_assignment(drawing, reminders, student_id):
    """Remove an assignment that is already submitted."""
    total = len(reminders.get_all(student_id))
    if not total:
        return "No assignments to remove."
    drawing.assignments_view(student_id, reminders)
    number = drawing.prompt_text("Remove", f"Number to remove (1-{total}):")
    # check it is a number before using int()
    if number and number.isdecimal() and reminders.remove(student_id, int(number)):
        return f"Removed assignment #{number}."
    return "Nothing removed."


def student_menu(drawing, attendance, classes, reminders, last_id=""):
    """Main menu for student. Return the ID so it can be reused."""
    student_id = select_student(drawing, last_id)
    if not student_id:
        return last_id
    options = [
        ("Register to class", "Join a class"),
        ("My class schedule", "Daily classes"),
        ("Add assignment", "New reminder"),
        ("View assignments", "Sorted by due date"),
        ("Colour calendar", "Due dates by month"),
        ("Mark as submitted", "Remove a reminder"),
        ("Back", "Return to main menu"),
    ]
    note = ""
    # loop the student menu until Back
    while True:
        mine = classes.classes_of(student_id)
        stats = f"{student_id}   |   My classes: {', '.join(mine) or 'none'}"
        choice = drawing.wait_for_menu_choice(
            "STUDENT MENU", options, stats_text=stats[:80], esc_choice=7,
            header_colour="#0F766E",
            status_note=note or reminders.alert_text(student_id))
        note = ""
        if choice == 1:
            note = register_to_class(drawing, attendance, classes, student_id)
        elif choice == 2:
            drawing.schedule_view(f"MY CLASSES - {student_id}", classes,
                                  codes=mine)
        elif choice == 3:
            add_assignment_menu(drawing, reminders, student_id)
        elif choice == 4:
            drawing.assignments_view(student_id, reminders)
        elif choice == 5:
            note = colour_calendar(drawing, reminders, student_id)
        elif choice == 6:
            note = submit_assignment(drawing, reminders, student_id)
        else:
            return student_id
