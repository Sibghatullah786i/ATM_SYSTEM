import unittest
import time
from decimal import Decimal

from services.security_service import SecurityService
from services.session_manager import Session, SessionManager
from services.audit_logger import AuditLogger
from data.seed_data import seed_bank
from exceptions import InvalidPINError, WeakPINError, SessionExpiredError


class TestSecurity(unittest.TestCase):
    def test_pin_hashing_never_stores_plaintext(self):
        pin_hash, salt = SecurityService.hash_pin("4581")
        self.assertNotEqual(pin_hash, "4581")
        self.assertTrue(SecurityService.verify_pin("4581", pin_hash, salt))
        self.assertFalse(SecurityService.verify_pin("1234", pin_hash, salt))

    def test_weak_pin_rejected(self):
        with self.assertRaises(WeakPINError):
            SecurityService.validate_pin_strength("0000")
        with self.assertRaises(WeakPINError):
            SecurityService.validate_pin_strength("1234")
        with self.assertRaises(WeakPINError):
            SecurityService.validate_pin_strength("12")  # too short
        with self.assertRaises(WeakPINError):
            SecurityService.validate_pin_strength("abcd")  # not numeric

    def test_pin_change_requires_current_pin(self):
        bank = seed_bank()
        card = bank.get_card_by_number("4111111111111234")
        with self.assertRaises(InvalidPINError):
            SecurityService.change_pin(card, "0000", "7788", "7788")
        SecurityService.change_pin(card, "4581", "7788", "7788")
        self.assertTrue(SecurityService.verify_pin("7788", card.pin_hash, card.pin_salt))

    def test_pin_change_mismatch_confirmation(self):
        bank = seed_bank()
        card = bank.get_card_by_number("4111111111111234")
        with self.assertRaises(InvalidPINError):
            SecurityService.change_pin(card, "4581", "7788", "8877")

    def test_session_timeout(self):
        session = Session(card_id="C1", customer_id="CUST1", timeout_seconds=1)
        self.assertFalse(session.is_expired())
        time.sleep(1.2)
        self.assertTrue(session.is_expired())

    def test_session_manager_raises_after_expiry(self):
        sm = SessionManager()
        sm.start("C1", "CUST1")
        sm.current.timeout_seconds = 1
        time.sleep(1.2)
        with self.assertRaises(SessionExpiredError):
            sm.ensure_valid()

    def test_audit_logging_records_events_without_pin(self):
        logger = AuditLogger()
        event = logger.log("LOGIN_SUCCESS", "SUCCESS", "Customer authenticated.", reference="**** 1234")
        self.assertEqual(len(logger.recent()), 1)
        self.assertNotIn("4581", event.description)


if __name__ == "__main__":
    unittest.main()
