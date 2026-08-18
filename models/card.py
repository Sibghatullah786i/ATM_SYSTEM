"""
Card model. Demonstrates ENCAPSULATION: the PIN is never stored or exposed
as plaintext. Only a salted hash is kept, and it is only ever touched through
set_pin() / verify_pin() / change_pin().
"""
from __future__ import annotations

from datetime import date

CARD_STATUSES = ("ACTIVE", "BLOCKED", "EXPIRED")
MAX_PIN_ATTEMPTS = 3


class Card:
    def __init__(self, card_id: str, card_number: str, owner_id: str,
                 linked_account_ids: list[str], pin_hash: str, pin_salt: str,
                 expiry: date, status: str = "ACTIVE", failed_attempts: int = 0):
        self._card_id = card_id
        self._card_number = card_number
        self._owner_id = owner_id
        self._linked_account_ids = list(linked_account_ids)
        self._pin_hash = pin_hash          # never plaintext
        self._pin_salt = pin_salt
        self._expiry = expiry
        self._status = status
        self._failed_attempts = failed_attempts

    # ---- read-only encapsulated properties -----------------------------
    @property
    def card_id(self) -> str:
        return self._card_id

    @property
    def card_number(self) -> str:
        return self._card_number

    @property
    def masked_card_number(self) -> str:
        digits = self._card_number.replace(" ", "")
        return "**** **** **** " + digits[-4:]

    @property
    def owner_id(self) -> str:
        return self._owner_id

    @property
    def linked_account_ids(self) -> list[str]:
        return list(self._linked_account_ids)

    @property
    def status(self) -> str:
        return self._status

    @property
    def failed_attempts(self) -> int:
        return self._failed_attempts

    @property
    def expiry(self) -> date:
        return self._expiry

    @property
    def pin_hash(self) -> str:
        # Exposed only so the persistence layer can save it — still never plaintext.
        return self._pin_hash

    @property
    def pin_salt(self) -> str:
        return self._pin_salt

    def is_expired(self) -> bool:
        return date.today() > self._expiry

    # ---- controlled state transitions ----------------------------------
    def _set_status(self, status: str) -> None:
        if status not in CARD_STATUSES:
            raise ValueError(f"Invalid card status: {status}")
        self._status = status

    def block(self) -> None:
        self._set_status("BLOCKED")

    def unblock(self) -> None:
        """Administrative action only — resets attempts and reactivates the card."""
        self._set_status("ACTIVE")
        self._failed_attempts = 0

    def register_failed_attempt(self) -> int:
        self._failed_attempts += 1
        if self._failed_attempts >= MAX_PIN_ATTEMPTS:
            self.block()
        return self._failed_attempts

    def reset_attempts(self) -> None:
        self._failed_attempts = 0

    # Hash mutation is only ever called by SecurityService, never set directly.
    def _apply_new_pin_hash(self, pin_hash: str, pin_salt: str) -> None:
        self._pin_hash = pin_hash
        self._pin_salt = pin_salt

    def __repr__(self) -> str:
        return f"<Card {self.masked_card_number} status={self._status}>"
