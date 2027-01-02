"""Work as lecturer password. Only a scrambled (hashed) copy is saved."""
import hashlib
import os

# Set as shortest length for passoword.
MIN_LENGTH = 4


class LecturerAuth:
    """Set and check the Lecturer password."""
    def __init__(self, storage, data):
        self.storage = storage
        self.data = data

    def has_password(self):
        """True only if a password was created."""
        return "hash" in self.data["lecturer"]

    @staticmethod
    def _scramble(password, salt):
        """Hash the password so it cannot be read from file."""
        return hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), salt, 100_000).hex()

    def set_password(self, password):
        """Create a new password. It will be scrambled and saved."""
        salt = os.urandom(16)                   
        self.data["lecturer"] = {"salt": salt.hex(),
                                 "hash": self._scramble(password, salt)}
        self.storage.save(self.data)

    def check(self, password):
        """Check if the password is correct. Returns True or False."""
        saved = self.data["lecturer"]
        salt = bytes.fromhex(saved["salt"])
        return self._scramble(password, salt) == saved["hash"]
