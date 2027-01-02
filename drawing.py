"""Screen results using Turtle graphics."""
import calendar
from datetime import date

from helpers import DAY_NAMES, show_date
from window import Window

# (background, text colour) for table rows
GREEN = ("#86EFAC", "#14532D")      # new student on the day of registration
WHITE = ("white", "#0F172A")        # present
YELLOW = ("#FEF08A", "#713F12")     # absent 1-2 times
RED = ("#FCA5A5", "#7F1D1D")        # absent 3 times or more


class Drawing(Window):
    """Window plus all the screens that show results."""

    def table_view(self, title, columns, pages, empty_text):
        """
        One table layout used by every list screen.
        columns : list of (x position, heading)
        pages   : list of (subtitle, rows); each row is (cells, colours)
        """
        total_pages = max(1, len(pages))

        def draw_page(page):
            """Draw one page of the table."""
            screen, pen = self._ensure_window()
            screen.tracer(0)
            pen.clear()
            self._box(pen, -390, 340, 780, 680, "#F4F6F9", border="#F4F6F9")
            self._box(pen, -350, 305, 700, 64, "#1E3A8A", border="#0F172A")
            self._text(pen, 0, 263, title, 18, "white")

            subtitle, rows = pages[page] if pages else ("", [])
            self._text(pen, 0, 214, subtitle, 12, "#0F172A")
            if not rows:
                self._text(pen, 0, 40, empty_text, 14, "#475569")
            else:
                self._box(pen, -350, 192, 700, 30, "#1E293B")
                for x, heading in columns:
                    self._text(pen, x, 168, heading, 10, "white", align="left")
                for i, (cells, (background, foreground)) in enumerate(rows):
                    top = 158 - i * 35
                    self._box(pen, -350, top, 700, 31, background,
                              border="#CBD5E1", pensize=1)
                    for (x, _heading), cell in zip(columns, cells):
                        self._text(pen, x, top - 23, cell, 10, foreground,
                                   align="left")

            self._text(pen, 0, -305, f"Page {page + 1}/{total_pages}   |   "
                       "[←/→] Page   [Enter/Esc] Back", 11, "#334155")
            screen.update()

        self._safe(self._wait_for_dismiss, draw_page, total_pages)

    @staticmethod
    def split_pages(subtitle, rows, size=11):
        """Cut a long list of rows into page of 11 rows."""
        return [(subtitle, rows[i:i + size])
                for i in range(0, max(1, len(rows)), size)]

    # Attendance screens section
    def today_attendance_view(self, attendance):
        """ Show attended students today"""
        columns = [(-336, "ID"), (-200, "Name"), (220, "Status")]
        pages = []
        for session, record in attendance.today_sessions():
            rows = []
            for sid in record["present"]:
                new = attendance.is_new(sid, session)
                rows.append(((sid, attendance.name_of(sid)[:30],
                              "NEW" if new else "PRESENT"),
                             GREEN if new else WHITE))
            count = sum(1 for row in rows if row[1] == GREEN)
            subtitle = f"{session}   |   Present: {len(rows)}   |   New: {count}"
            pages += self.split_pages(subtitle, rows)
        self.table_view(f"TODAY'S ATTENDANCE ({date.today().isoformat()})",
                        columns, pages, "No attendance recorded today yet.")

    def sessions_view(self, attendance):
        """Attendance record of every session"""
        columns = [(-336, "ID"), (-225, "Name"), (50, "Class total"),
                   (230, "Status")]
        pages = []
        for session, record in sorted(attendance.data["attendance"].items()):
            code = session.split(" ", 1)[1]
            rows = []
            for sid in attendance.session_students(session):
                present, absent = attendance.stats(sid, code)
                total = present + absent
                rate = present / total * 100 if total else 0
                summary = f"{present}/{total} ({rate:.0f}%)" if total else "-"
                if attendance.is_new(sid, session):
                    tag = "NEW" if sid in record["present"] else "NEW (not in)"
                    colours = GREEN
                elif sid in record["present"]:
                    tag, colours = "PRESENT", WHITE
                else:
                    times = attendance.stats(sid, code, until=session)[1]
                    tag, colours = f"ABSENT x{times}", RED if times >= 3 else YELLOW
                rows.append(((sid, attendance.name_of(sid)[:24], summary, tag),
                             colours))
            subtitle = (f"{session}   |   Present: {len(record['present'])}"
                        f"/{len(rows)}   |   Green = new")
            pages += self.split_pages(subtitle, rows)
        self.table_view("ATTENDANCE RECORDS", columns, pages,
                        "No attendance sessions recorded yet.")

    def students_view(self, students):
        """List all registered students"""
        columns = [(-336, "ID"), (-200, "Name"), (210, "Registered")]
        today = date.today().isoformat()
        rows = [((sid, str(info.get("name", "-"))[:30],
                  info.get("registered", "-")),
                 GREEN if info.get("registered") == today else WHITE)
                for sid, info in sorted(students.items())]
        self.table_view(f"ALL REGISTERED STUDENTS ({len(rows)})", columns,
                        self.split_pages("Green = registered today", rows),
                        "No students registered yet.")

    
    def schedule_view(self, title, classes, codes=None):
        """Timetable, starting with latest day."""
        columns = [(-336, "Time"), (-160, "Class"), (80, "Venue")]
        today = date.today().weekday()
        pages = []
        for offset in range(7):
            # goes back to monday after reach sunday.
            day = (today + offset) % 7
            rows = [((f"{start} - {end}", code, venue or "-"), WHITE)
                    for start, end, code, venue in classes.day_slots(day, codes)]
            label = DAY_NAMES[day] + ("  (today)" if offset == 0 else "")
            pages.append((label, rows[:11]))
        self.table_view(title, columns, pages, "No classes on this day.")

   
    def assignments_view(self, student_id, reminders):
        """Use to show all student's assignments"""
        columns = [(-336, "No"), (-290, "Due date"), (-190, "Course"),
                   (-80, "Assignment"), (210, "Days / status")]
        rows = []
        for number, item in enumerate(reminders.get_all(student_id), start=1):
            due, course, title = item
            label, colour = reminders.status(due)
            text_colour = "white" if colour in ("red", "gray") else "#0F172A"
            rows.append(((number, show_date(due), course[:10], title[:30],
                          f"{reminders.days_left(due)}d ({label})"),
                         (colour, text_colour)))
        self.table_view(f"ASSIGNMENTS - {student_id} ({len(rows)})", columns,
                        self.split_pages("", rows), "No assignments found.")

    def calendar_view(self, weeks, colours, year, month, student_id=""):
        """Draw monthly color calendar for assignments"""
        def draw_page(_page):
            screen, pen = self._ensure_window()
            screen.tracer(0)
            pen.clear()

            self._box(pen, -390, 340, 780, 680, "#F4F6F9", border="#F4F6F9", pensize=1)
            self._box(pen, -350, 305, 700, 70, "#0F766E", border="#134E4A", pensize=2)
            title = f"{calendar.month_name[month]} {year}"
            if student_id:
                title += f"  ({student_id})"
            self._text(pen, 0, 260, title, 20, "white")

            width, height = 94, 68
            left, top = -329, 192

            for col, day_name in enumerate("Mon Tue Wed Thu Fri Sat Sun".split()):
                self._text(
                    pen, left + col * width + width / 2, top + 14, day_name, 12, "#0F172A"
                )
            # nested loop
            for row, week in enumerate(weeks):
                for col, day in enumerate(week):
                    x = left + col * width
                    y = top - row * height
                    fill = colours.get(day, "white") if day else "#E2E8F0"
                    border = "#1E293B" if day else "#CBD5E1"
                    self._box(pen, x, y, width, height, fill, border=border, pensize=2)
                    if day:
                        text_col = "white" if fill in ("red", "gray") else "#0F172A"
                        self._text(
                            pen, x + width / 2, y - height / 2 - 10, str(day), 15, text_col
                        )

            #List of tuples for color legend.
            legend = [
                ("red", "<=3d Red"),
                ("yellow", "<=7d Yellow"),
                ("light blue", "Later"),
                ("gray", "Overdue"),
            ]
            lx = -315
            for swatch, label in legend:
                self._box(pen, lx, -242, 24, 20, swatch, border="#1E293B", pensize=1.5)
                self._text(pen, lx + 30, -260, label, 10, "#0F172A", align="left")
                lx += 160

            self._text(
                pen, 0, -305, "Press [Enter] or [Esc] to return to Student Menu", 11, "#334155"
            )
            screen.update()

        self._safe(self._wait_for_dismiss, draw_page, 1)
