"""auth.py - lecturer password. Only a scrambled (hashed) copy is saved."""
import hashlib
import os

MIN_LENGTH = 4


class LecturerAuth:
    def __init__(self, storage, data):
        self.storage = storage
        self.data = data

    def has_password(self):
        return "hash" in self.data["lecturer"]

    @staticmethod
    def _scramble(password, salt):
        """One-way hash, so the real password is never written to the file."""
        return hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), salt, 100_000).hex()

    def set_password(self, password):
        salt = os.urandom(16)                   # random value for each password
        self.data["lecturer"] = {"salt": salt.hex(),
                                 "hash": self._scramble(password, salt)}
        self.storage.save(self.data)

    def check(self, password):
        saved = self.data["lecturer"]
        salt = bytes.fromhex(saved["salt"])
        return self._scramble(password, salt) == saved["hash"]
