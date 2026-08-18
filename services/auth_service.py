"""
AuthenticationService — card lookup, PIN verification, 3-attempt lockout,
and session creation. Keeps authentication logic separate from the GUI and
from general transaction business logic (per spec section 37).
"""
from __future__ import annotations

from models.bank import Bank
from models.card import MAX_PIN_ATTEMPTS
from exceptions import (
    CardBlockedError,
    CardExpiredError,
    InvalidAccountError,
    InvalidPINError,
)
from services.security_service import SecurityService
from services.session_manager import SessionManager
from services.audit_logger import AuditLogger


class AuthenticationService:
    def __init__(self, bank: Bank, session_manager: SessionManager, audit_logger: AuditLogger):
        self.bank = bank
        self.session_manager = session_manager
        self.audit_logger = audit_logger

    def identify_card(self, card_number: str):
        card = self.bank.get_card_by_number(card_number.strip())
        if not card:
            raise InvalidAccountError("Card not recognized. Please check the card number.")
        return card

    def login(self, card_number: str, pin: str):
        """Returns (card, session) on success. Raises on failure, having already
        recorded the failed attempt and audit event."""
        card = self.identify_card(card_number)

        if card.status == "BLOCKED":
            self.audit_logger.log(
                "LOGIN_FAILED", "BLOCKED", "Login attempted on a blocked card.",
                reference=card.masked_card_number,
            )
            raise CardBlockedError(
                "Your card has been blocked because of multiple incorrect PIN attempts. "
                "Please contact your bank.",
            )

        if card.is_expired():
            card._set_status("EXPIRED") if card.status != "EXPIRED" else None
            self.audit_logger.log(
                "LOGIN_FAILED", "EXPIRED", "Login attempted on an expired card.",
                reference=card.masked_card_number,
            )
            raise CardExpiredError("This card has expired. Please contact your bank.")

        if not SecurityService.verify_pin(pin, card.pin_hash, card.pin_salt):
            attempts = card.register_failed_attempt()
            remaining = MAX_PIN_ATTEMPTS - attempts
            if card.status == "BLOCKED":
                self.audit_logger.log(
                    "CARD_BLOCKED", "BLOCKED",
                    "Card blocked after 3 consecutive incorrect PIN attempts.",
                    reference=card.masked_card_number,
                )
                raise CardBlockedError(
                    "Your card has been blocked because of multiple incorrect PIN attempts. "
                    "Please contact your bank.",
                )
            self.audit_logger.log(
                "LOGIN_FAILED", "FAILED",
                f"Incorrect PIN entered. Attempt {attempts}/{MAX_PIN_ATTEMPTS}.",
                reference=card.masked_card_number,
            )
            raise InvalidPINError(
                f"Incorrect PIN. Attempt {attempts}/{MAX_PIN_ATTEMPTS}.",
                details={"attempts": attempts, "remaining": remaining},
            )

        card.reset_attempts()
        session = self.session_manager.start(card.card_id, card.owner_id)
        self.audit_logger.log(
            "LOGIN_SUCCESS", "SUCCESS", "Customer authenticated successfully.",
            reference=card.masked_card_number,
        )
        return card, session

    def logout(self, card=None):
        self.audit_logger.log(
            "LOGOUT", "SUCCESS", "Customer logged out.",
            reference=card.masked_card_number if card else None,
        )
        self.session_manager.end("LOGOUT")
