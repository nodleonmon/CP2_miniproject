"""This file is used to read and write the JSON file."""
import json
import os

#Keep data as .json in the same folder as the code.
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json")

# Main parts of data.json that will work as dictionary to store data.
SECTIONS = ("students", "attendance", "reminders", "classes", "lecturer")


class Storage:

    """This part handle loading and saving data."""
    def __init__(self, filename=DATA_FILE):
        self.filename = filename

    def load(self):
        """Read the JSON file into a dictionary; back up if corrupted using .bak."""
        data = {key: {} for key in SECTIONS}
        try:
            with open(self.filename, "r", encoding="utf-8") as file:
                loaded = json.load(file)
            if isinstance(loaded, dict):
            # Only copy the section that have correct dictionary type.
                for key in SECTIONS:
                    if isinstance(loaded.get(key), dict):
                        data[key].update(loaded[key])
        # Running the coded with no file make this as first run to create the file.
        except FileNotFoundError:
            pass                                   
        except json.JSONDecodeError:
            os.replace(self.filename, self.filename + ".bak")
            print("data.json was damaged. It was saved as data.json.bak")
        return data

    def save(self, data):
        """Write to file to save the whole data."""
        with open(self.filename, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)
