"""
Run this file to start the program.
Lecturer: password login, attendance, registration, timetable, records.
Student : class registration, daily class schedule, set assignment reminders.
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
    """Start the program by loading data, creating managers and showing the main menu."""
    # read data once and all manager share same data and storage
    storage = Storage()
    data = storage.load()
    classes = ClassManager(storage, data)
    # Convert old data to new format if needed.
    classes.upgrade_old_data()          
    attendance = AttendanceManager(storage, data, classes)
    reminders = ReminderManager(storage, data)
    auth = LecturerAuth(storage, data)

    drawing = Drawing()
    # Turtle drawing
    drawing.opening()
    last_student_id = ""
    # Work as menu options as a list of tupple.
    options = [
        ("Lecturer", "Password needed"),
        ("Student", "Classes, schedule & reminders"),
        ("Exit", "Save & close Class Assistant"),
    ]

    # Loop main menu until user choose exit.
    while True:
        stats = (f"Students: {len(data['students'])}   |   "
                 f"Classes: {len(data['classes'])}   |   "
                 f"Sessions: {len(data['attendance'])}")
        choice = drawing.wait_for_menu_choice(
            "Class Assistant", options, stats_text=stats, esc_choice=3)
        # If lecturer choose, it will go to lecturer menu. If student choose, it will go to student menu.
        if choice == 1:
            lecturer_menu(drawing, attendance, classes, auth)
        elif choice == 2:
            last_student_id = student_menu(
                drawing, attendance, classes, reminders, last_student_id)
        else:
            break

    #Turtle screen close.
    drawing.closing()


if __name__ == "__main__":
    main()
