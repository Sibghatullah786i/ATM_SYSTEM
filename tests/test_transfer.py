import unittest
from decimal import Decimal

from data.seed_data import seed_bank
from services.session_manager import SessionManager
from services.audit_logger import AuditLogger
from services.cash_manager import CashManager
from services.transaction_service import TransactionService
from services.auth_service import AuthenticationService
from exceptions import InsufficientBalanceError, InvalidAccountError, AccountInactiveError


class TestTransfer(unittest.TestCase):
    def setUp(self):
        self.bank = seed_bank()
        self.audit = AuditLogger()
        self.auth = AuthenticationService(self.bank, SessionManager(), self.audit)
        self.ts = TransactionService(self.bank, CashManager(), self.audit)
        self.card, _ = self.auth.login("4111111111111234", "4581")
        self.savings = self.bank.accounts_for_customer(self.card.owner_id)[0]
        self.current = self.bank.accounts_for_customer(self.card.owner_id)[1]

    def test_valid_transfer(self):
        debit, credit = self.ts.transfer(self.card, self.savings, self.current.account_number, Decimal("5000"))
        self.assertEqual(debit.status, "SUCCESS")
        self.assertEqual(credit.status, "SUCCESS")
        self.assertEqual(self.current.balance, Decimal("125000"))

    def test_invalid_receiver(self):
        with self.assertRaises(InvalidAccountError):
            self.ts.transfer(self.card, self.savings, "00000000000000", Decimal("1000"))

    def test_same_sender_receiver(self):
        with self.assertRaises(InvalidAccountError):
            self.ts.transfer(self.card, self.savings, self.savings.account_number, Decimal("1000"))

    def test_insufficient_balance(self):
        # Within the daily transfer limit (200,000) but above the savings account's
        # available balance (75,000 - 5,000 min balance = 70,000).
        with self.assertRaises(InsufficientBalanceError):
            self.ts.transfer(self.card, self.savings, self.current.account_number, Decimal("90000"))

    def test_inactive_receiving_account(self):
        self.current.set_status("INACTIVE")
        with self.assertRaises(AccountInactiveError):
            self.ts.transfer(self.card, self.savings, self.current.account_number, Decimal("1000"))


if __name__ == "__main__":
    unittest.main()
