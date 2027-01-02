"""Turtle window: drawing tools, input boxes and menus."""
import getpass
import time
import tkinter
import turtle
from tkinter import simpledialog


def show_menu(title, *options):
    """Text menu in console, used if the turtle window is closed."""
    print(f"\n{' ' + title + ' ':=^45}")
    for number, option in enumerate(options, start=1):
        print(f"  {number}. {option}")
    # keep asking until a valid number is entered
    while True:
        choice = input("Choose: ").strip()
        if choice in [str(n) for n in range(1, len(options) + 1)]:
            return int(choice)
        print(f"  Please enter 1 to {len(options)}.")


class Window:

    """Basic turtle drawing and keyboard control."""
    def __init__(self):
        self.screen = None
        self.pen = None

    def _ensure_window(self, force_setup=False):
        """Create the turtle screen and pen if not ready yet."""
        try:
            if self.screen is None:
                self.screen = turtle.Screen()
                force_setup = True
            if force_setup:
                self.screen.setup(780, 680)
                self.screen.title("Class Assistant")
            if self.pen is None:
                self.pen = turtle.Turtle()
                self.pen.hideturtle()
                self.pen.speed(0)
        except (turtle.Terminator, tkinter.TclError):
            self.screen = turtle.Screen()
            self.screen.setup(780, 680)
            self.screen.title("Class Assistant")
            self.pen = turtle.Turtle()
            self.pen.hideturtle()
            self.pen.speed(0)
        return self.screen, self.pen

    def _box(self, pen, x, y, width, height, colour, border="black", pensize=2):
        """Draw a filled rectangle, (x, y) is the top-left corner."""
        pen.penup()
        pen.goto(x, y)
        pen.pendown()
        pen.pensize(pensize)
        pen.pencolor(border)
        pen.fillcolor(colour)
        pen.begin_fill()
        # a rectangle has 4 sides, turn 90 degrees each time
        for side in (width, height, width, height):
            pen.forward(side)
            pen.right(90)
        pen.end_fill()

    def _text(self, pen, x, y, message, size=13, colour="black", align="center"):
        """Write text at position (x, y)."""
        pen.penup()
        pen.goto(x, y)
        pen.pencolor(colour)
        pen.write(message, align=align, font=("Arial", int(size), "bold"))

    def _safe(self, draw, *args):
        """Run a drawing function without crashing if window is closed."""
        try:
            draw(*args)
        except (turtle.Terminator, tkinter.TclError):
            print("(Drawing window is not available.)")

    def opening(self):
        """Turtle opening screen."""
        self._safe(self._opening)

    def _opening(self):
        screen, pen = self._ensure_window(force_setup=True)
        screen.tracer(0)
        pen.clear()
        self._box(pen, -390, 340, 780, 680, "#EFF6FF", border="#EFF6FF", pensize=1)
        self._box(pen, -310, 140, 620, 130, "#1E3A8A", border="#0F172A", pensize=3)
        self._text(pen, 0, 82, "Class Assistant", 28, "white")
        self._text(pen, 0, 42, "Attendance, Class Schedule & Reminder Calendar", 13, "#DBEAFE")
        pen.pensize(4)
        pen.pencolor("#0F766E")
        pen.fillcolor("#99F6E4")
        pen.penup()
        pen.goto(0, -145)
        pen.pendown()
        pen.begin_fill()
        # draw the circle behind the word READY
        pen.circle(75)
        pen.end_fill()
        self._text(pen, 0, -82, "READY", 16, "#0F172A")
        self._text(pen, 0, -210, "Loading interactive Turtle interface...", 12, "#334155")
        screen.update()
        time.sleep(1.0)

    def closing(self):
        """Turtle goodbye screen."""
        self._safe(self._closing)

    def _closing(self):
        screen, pen = self._ensure_window()
        screen.tracer(1)
        pen.clear()
        pen.pensize(5)
        pen.penup()
        pen.goto(0, -100)
        pen.pendown()
        pen.fillcolor("yellow")
        pen.begin_fill()
        # yellow circle for the smiley face
        pen.circle(120)
        pen.end_fill()
        # loop to draw the two eyes
        for x in (-45, 45):
            pen.penup()
            pen.goto(x, 50)
            pen.dot(30)
        pen.goto(-60, -10)
        pen.setheading(-60)
        pen.pendown()
        # arc for the smile
        pen.circle(70, 120)
        self._text(pen, 0, -170, "Goodbye! Closing class reminder.", 20)
        try:
            time.sleep(1.2)
            turtle.bye()
        except tkinter.TclError:
            pass

    def prompt_text(self, title, prompt):
        """Ask the user to type something. Return None if cancelled."""
        try:
            screen, _ = self._ensure_window()
            screen.update()
            value = turtle.textinput(title, prompt)
            screen.listen()
            return value.strip() if value is not None else None
        except (turtle.Terminator, tkinter.TclError):
            text = input(f"{prompt} (blank = cancel): ").strip()
            return text or None

    def prompt_password(self, title, prompt):
        """use for password entry. Same as prompt_text but shows **** when typing."""
        try:
            screen, _ = self._ensure_window()
            screen.update()
            value = simpledialog.askstring(
                title, prompt, show="*",
                parent=screen.getcanvas().winfo_toplevel())
            screen.listen()
            return value
        # use console input if the window is closed
        except (turtle.Terminator, tkinter.TclError):
            return getpass.getpass(f"{prompt} (blank = cancel): ") or None

    def _wait_for_dismiss(self, draw_page, total_pages=1, extra_keys=None):
        """Show a result screen. Arrows change page, Enter/Esc go back."""
        # dictionary so the inner functions can change the values
        state = {"page": 0, "done": False, "closed": False, "busy": False}
        extra_keys = extra_keys or []

        def render():
            if state["busy"]:
                return
            state["busy"] = True
            try:
                draw_page(state["page"])
            finally:
                state["busy"] = False

        def prev_page():
            if total_pages > 1:
                # modulo % makes the page wrap around
                state["page"] = (state["page"] - 1) % total_pages
                render()

        def next_page():
            if total_pages > 1:
                state["page"] = (state["page"] + 1) % total_pages
                render()

        def finish():
            state["done"] = True

        bound = ["Left", "Right", "Up", "Down", "Return", "Escape", "space"] + extra_keys
        try:
            screen, _ = self._ensure_window()
            render()
            screen.listen()
            screen.onkeypress(prev_page, "Left")
            screen.onkeypress(prev_page, "Up")
            screen.onkeypress(next_page, "Right")
            screen.onkeypress(next_page, "Down")
            screen.onkeypress(finish, "Return")
            screen.onkeypress(finish, "Escape")
            screen.onkeypress(finish, "space")

            # wait here until the user presses Enter or Esc
            while not state["done"]:
                try:
                    screen.update()
                except tkinter.TclError:
                    state["closed"] = True
                    break
                time.sleep(0.05)
        except (turtle.Terminator, tkinter.TclError):
            state["closed"] = True
        finally:
            try:
                if self.screen is not None:
                    # remove the key bindings before leaving
                    for key in bound:
                        self.screen.onkeypress(None, key)
            except (turtle.Terminator, tkinter.TclError):
                pass

    def draw_menu(
        self,
        title,
        options,
        selected,
        stats_text="",
        last_key="",
        header_colour="steel blue",
        status_note="",
    ):
        """Draw the menu buttons, highlight the selected one."""
        screen, pen = self._ensure_window()
        screen.tracer(0)
        pen.clear()

        self._box(pen, -390, 340, 780, 680, "#F4F6F9", border="#F4F6F9", pensize=1)
        self._box(pen, -350, 305, 700, 72, header_colour, border="#1E293B", pensize=2)
        self._text(pen, 0, 258, title, 21, "white")

        if stats_text:
            self._text(pen, 0, 200, stats_text, 11, "#334155")

        count = len(options)
        # button size depends on how many options there are
        if count > 5:
            card_h, gap, start_y = 46, 56, 170
        elif count >= 4:
            card_h, gap, start_y = 56, 72, 154
        else:
            card_h, gap, start_y = 72, 94, 124

        # draw one button for each option
        for idx, (label, subtitle) in enumerate(options):
            is_selected = idx == selected
            top_y = start_y - idx * gap
            fill = "#DBEAFE" if is_selected else "white"
            border = "#1D4ED8" if is_selected else "#CBD5E1"
            thickness = 4 if is_selected else 2

            self._box(pen, -310, top_y, 620, card_h, fill, border=border, pensize=thickness)
            prefix = "▶ " if is_selected else "  "
            self._text(
                pen,
                -290,
                top_y - 24,
                f"{prefix}{idx + 1}. {label}",
                13 if count >= 4 else 15,
                "#0F172A",
                align="left",
            )
            self._text(
                pen, 290, top_y - card_h + 10, subtitle, 10, "#475569", align="right"
            )

        if status_note:
            self._text(pen, 0, -258, status_note, 10, "#0F766E")

        footer = f"Keys: [1-{count}] Select   [↑/↓] Move   [Enter] Open   [Esc] Back/Exit"
        if last_key:
            footer += f"   |   Last: {last_key}"
        self._text(pen, 0, -305, footer, 10, "#334155")

        screen.update()

    def wait_for_menu_choice(
        self,
        title,
        options,
        stats_text="",
        header_colour="steel blue",
        esc_choice=None,
        status_note="",
    ):
        """Wait for a key press and return the chosen number."""
        count = len(options)
        fallback_esc = count if esc_choice is None else esc_choice
        state = {"selected": 0, "choice": None, "last_key": "", "closed": False}

        def render():
            self.draw_menu(
                title,
                options,
                state["selected"],
                stats_text,
                state["last_key"],
                header_colour,
                status_note,
            )

        def move(delta):
            state["selected"] = (state["selected"] + delta) % count
            state["last_key"] = "Up" if delta < 0 else "Down"
            render()

        def pick(index):
            state["selected"] = index
            state["last_key"] = str(index + 1)
            render()
            state["choice"] = index + 1

        def confirm():
            state["last_key"] = "Enter"
            state["choice"] = state["selected"] + 1

        def escape_action():
            state["last_key"] = "Esc"
            state["choice"] = fallback_esc

        bound_keys = ["Up", "Down", "Return", "Escape"] + [
            str(i) for i in range(1, count + 1)
        ]

        try:
            screen, _ = self._ensure_window()
            render()
            screen.listen()
            screen.onkeypress(lambda: move(-1), "Up")
            screen.onkeypress(lambda: move(1), "Down")
            # bind number keys 1, 2, 3 ... to the options
            for idx in range(count):
                screen.onkeypress(lambda i=idx: pick(i), str(idx + 1))
            screen.onkeypress(confirm, "Return")
            screen.onkeypress(escape_action, "Escape")

            # wait until an option is chosen
            while state["choice"] is None:
                try:
                    screen.update()
                except tkinter.TclError:
                    state["closed"] = True
                    break
                time.sleep(0.05)
        except (turtle.Terminator, tkinter.TclError):
            state["closed"] = True
        finally:
            try:
                if self.screen is not None:
                    for key in bound_keys:
                        self.screen.onkeypress(None, key)
            except (turtle.Terminator, tkinter.TclError):
                pass

        if state["closed"]:
            return show_menu(title, *(label for label, _ in options))
        return state["choice"]
