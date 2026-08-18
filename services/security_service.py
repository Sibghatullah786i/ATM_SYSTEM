"""
SecurityService — everything PIN-related lives here so it is never scattered
across the codebase. Uses salted PBKDF2-HMAC-SHA256 hashing (Python stdlib,
no plaintext PIN ever touches disk, memory-only for the duration of entry).
"""
from __future__ import annotations

import hashlib
import hmac
import secrets

from exceptions import InvalidPINError, WeakPINError

WEAK_PINS = {
    "0000", "1111", "2222", "3333", "4444", "5555", "6666", "7777", "8888",
    "9999", "1234", "4321", "0123", "1212", "123456", "654321", "000000",
}
PBKDF2_ITERATIONS = 200_000


class SecurityService:
    @staticmethod
    def validate_pin_strength(pin: str) -> None:
        if not pin.isdigit():
            raise WeakPINError("PIN must contain digits only.")
        if not (4 <= len(pin) <= 6):
            raise WeakPINError("PIN must be between 4 and 6 digits.")
        if pin in WEAK_PINS:
            raise WeakPINError("This PIN is too common/weak. Please choose another.")
        if len(set(pin)) == 1:
            raise WeakPINError("PIN cannot be all the same digit.")

    @staticmethod
    def hash_pin(pin: str, salt: str | None = None) -> tuple[str, str]:
        """Returns (hash_hex, salt_hex). Never call with an already-weak PIN."""
        salt = salt or secrets.token_hex(16)
        digest = hashlib.pbkdf2_hmac(
            "sha256", pin.encode("utf-8"), bytes.fromhex(salt), PBKDF2_ITERATIONS
        )
        return digest.hex(), salt

    @staticmethod
    def verify_pin(pin: str, stored_hash: str, salt: str) -> bool:
        candidate, _ = SecurityService.hash_pin(pin, salt)
        return hmac.compare_digest(candidate, stored_hash)

    @classmethod
    def set_pin(cls, card, pin: str) -> None:
        """Set a card's PIN for the first time (or by an admin) — bypasses
        'current PIN' verification. Still enforces strength rules."""
        cls.validate_pin_strength(pin)
        pin_hash, salt = cls.hash_pin(pin)
        card._apply_new_pin_hash(pin_hash, salt)

    @classmethod
    def change_pin(cls, card, current_pin: str, new_pin: str, confirm_pin: str) -> None:
        """Customer-initiated PIN change: requires proof of the current PIN."""
        if not cls.verify_pin(current_pin, card.pin_hash, card.pin_salt):
            raise InvalidPINError("Current PIN is incorrect.")
        if new_pin != confirm_pin:
            raise InvalidPINError("New PIN and confirmation do not match.")
        cls.validate_pin_strength(new_pin)
        if cls.verify_pin(new_pin, card.pin_hash, card.pin_salt):
            raise WeakPINError("New PIN must be different from the current PIN.")
        pin_hash, salt = cls.hash_pin(new_pin)
        card._apply_new_pin_hash(pin_hash, salt)
