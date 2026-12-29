"""
Class Assistant - run this file.
Lecturer: password login, attendance, registration, timetable, records.
Student : class registration, daily class schedule, assignment reminders.
"""
from attendance import AttendanceManager
from auth import LecturerAuth
from classes import ClassManager
from drawing import Drawing
from lecturer_menus import lecturer_menu
from reminders import ReminderManager
from storage import Storage
from student_menus import student_menu


def main():
    # Load data.json once; every manager shares the same dictionary
    storage = Storage()
    data = storage.load()
    classes = ClassManager(storage, data)
    classes.upgrade_old_data()          # data from the earlier version
    attendance = AttendanceManager(storage, data, classes)
    reminders = ReminderManager(storage, data)
    auth = LecturerAuth(storage, data)

    drawing = Drawing()
    drawing.opening()
    last_student_id = ""
    options = [
        ("Lecturer", "Password needed"),
        ("Student", "Classes, schedule & reminders"),
        ("Exit", "Save & close Class Assistant"),
    ]

    while True:
        stats = (f"Students: {len(data['students'])}   |   "
                 f"Classes: {len(data['classes'])}   |   "
                 f"Sessions: {len(data['attendance'])}")
        choice = drawing.wait_for_menu_choice(
            "Class Assistant", options, stats_text=stats, esc_choice=3)
        if choice == 1:
            lecturer_menu(drawing, attendance, classes, auth)
        elif choice == 2:
            last_student_id = student_menu(
                drawing, attendance, classes, reminders, last_student_id)
        else:
            break

    drawing.closing()


if __name__ == "__main__":
    main()
