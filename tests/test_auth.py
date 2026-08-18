import unittest
from decimal import Decimal

from data.seed_data import seed_bank
from services.session_manager import SessionManager
from services.audit_logger import AuditLogger
from services.auth_service import AuthenticationService
from exceptions import CardBlockedError, InvalidPINError, InvalidAccountError


class TestAuthentication(unittest.TestCase):
    def setUp(self):
        self.bank = seed_bank()
        self.auth = AuthenticationService(self.bank, SessionManager(), AuditLogger())

    def test_correct_pin_logs_in(self):
        card, session = self.auth.login("4111111111111234", "4581")
        self.assertEqual(card.card_id, "CARD-0001")
        self.assertEqual(session.status, "ACTIVE")

    def test_incorrect_pin_raises(self):
        with self.assertRaises(InvalidPINError):
            self.auth.login("4111111111111234", "0000")

    def test_unknown_card_raises(self):
        with self.assertRaises(InvalidAccountError):
            self.auth.login("9999999999999999", "1111")

    def test_three_failed_attempts_blocks_card(self):
        for _ in range(2):
            with self.assertRaises(InvalidPINError):
                self.auth.login("4111111111111234", "0000")
        with self.assertRaises(CardBlockedError):
            self.auth.login("4111111111111234", "0000")
        card = self.bank.get_card_by_number("4111111111111234")
        self.assertEqual(card.status, "BLOCKED")

    def test_blocked_card_rejects_even_correct_pin(self):
        for _ in range(3):
            try:
                self.auth.login("4111111111111234", "0000")
            except Exception:
                pass
        with self.assertRaises(CardBlockedError):
            self.auth.login("4111111111111234", "4581")

    def test_expired_card(self):
        from datetime import date, timedelta
        card = self.bank.get_card_by_number("4111111111111234")
        card._expiry = date.today() - timedelta(days=1)
        from exceptions import CardExpiredError
        with self.assertRaises(CardExpiredError):
            self.auth.login("4111111111111234", "4581")


if __name__ == "__main__":
    unittest.main()
