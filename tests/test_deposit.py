import unittest
from decimal import Decimal

from data.seed_data import seed_bank
from services.session_manager import SessionManager
from services.audit_logger import AuditLogger
from services.cash_manager import CashManager
from services.transaction_service import TransactionService
from services.auth_service import AuthenticationService
from exceptions import InvalidAmountError


class TestDeposit(unittest.TestCase):
    def setUp(self):
        self.bank = seed_bank()
        self.audit = AuditLogger()
        self.auth = AuthenticationService(self.bank, SessionManager(), self.audit)
        self.ts = TransactionService(self.bank, CashManager(), self.audit)
        self.card, _ = self.auth.login("4111111111111234", "4581")
        self.account = self.bank.accounts_for_customer(self.card.owner_id)[0]

    def test_valid_deposit(self):
        txn = self.ts.deposit(self.card, self.account, Decimal("10000"))
        self.assertEqual(txn.status, "SUCCESS")
        self.assertEqual(self.account.balance, Decimal("85000"))

    def test_zero_deposit(self):
        with self.assertRaises(InvalidAmountError):
            self.ts.deposit(self.card, self.account, Decimal("0"))

    def test_negative_deposit(self):
        with self.assertRaises(InvalidAmountError):
            self.ts.deposit(self.card, self.account, Decimal("-100"))


if __name__ == "__main__":
    unittest.main()
