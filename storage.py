"""storage.py - reads and writes the JSON file."""
import json
import os

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json")

# Every section of data.json is a dictionary
SECTIONS = ("students", "attendance", "reminders", "classes", "lecturer")


class Storage:
    """Handles reading and writing application data in JSON format."""

    def __init__(self, filename=DATA_FILE):
        self.filename = filename

    def load(self):
        """Read the JSON file into a dictionary; back up if corrupted."""
        data = {key: {} for key in SECTIONS}
        try:
            with open(self.filename, "r", encoding="utf-8") as file:
                loaded = json.load(file)
            if isinstance(loaded, dict):
                for key in SECTIONS:
                    if isinstance(loaded.get(key), dict):
                        data[key].update(loaded[key])
        except FileNotFoundError:
            pass                                    # first run
        except json.JSONDecodeError:
            os.replace(self.filename, self.filename + ".bak")
            print("data.json was damaged. It was saved as data.json.bak")
        return data

    def save(self, data):
        """Write the dictionary back to the JSON file."""
        with open(self.filename, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)
