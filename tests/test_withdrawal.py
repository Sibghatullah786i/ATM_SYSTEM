import unittest
from decimal import Decimal

from data.seed_data import seed_bank
from services.session_manager import SessionManager
from services.audit_logger import AuditLogger
from services.cash_manager import CashManager
from services.transaction_service import TransactionService
from services.auth_service import AuthenticationService
from exceptions import (
    InvalidAmountError, InsufficientBalanceError, DailyLimitExceededError,
    InsufficientATMFundsError, UnsupportedDenominationError,
)


class TestWithdrawal(unittest.TestCase):
    def setUp(self):
        self.bank = seed_bank()
        self.audit = AuditLogger()
        self.auth = AuthenticationService(self.bank, SessionManager(), self.audit)
        self.cash = CashManager()
        self.ts = TransactionService(self.bank, self.cash, self.audit)
        self.card, _ = self.auth.login("4111111111111234", "4581")
        self.account = self.bank.accounts_for_customer(self.card.owner_id)[0]  # savings, 75000

    def test_valid_withdrawal(self):
        txn, plan = self.ts.withdraw(self.card, self.account, Decimal("1000"))
        self.assertEqual(txn.status, "SUCCESS")
        self.assertEqual(self.account.balance, Decimal("75000") - Decimal("1050"))

    def test_negative_amount(self):
        with self.assertRaises(InvalidAmountError):
            self.ts.withdraw(self.card, self.account, Decimal("-500"))

    def test_zero_amount(self):
        with self.assertRaises(InvalidAmountError):
            self.ts.withdraw(self.card, self.account, Decimal("0"))

    def test_below_minimum(self):
        with self.assertRaises(InvalidAmountError):
            self.ts.withdraw(self.card, self.account, Decimal("100"))

    def test_insufficient_balance(self):
        # Force a low balance so the requested amount clearly exceeds what's available.
        self.account._balance = Decimal("5500")  # available = 5500 - 5000 min = 500
        with self.assertRaises(InsufficientBalanceError):
            self.ts.withdraw(self.card, self.account, Decimal("1000"))

    def test_over_max_per_transaction(self):
        current = self.bank.accounts_for_customer(self.card.owner_id)[1]
        with self.assertRaises(InvalidAmountError):
            self.ts.withdraw(self.card, current, Decimal("60000"))

    def test_daily_limit_exceeded(self):
        # Use an ATM stocked heavily so cash availability never interferes with this test.
        rich_cash = CashManager(initial_stock={5000: 100, 1000: 100, 500: 100})
        ts = TransactionService(self.bank, rich_cash, self.audit)
        current = self.bank.accounts_for_customer(self.card.owner_id)[1]  # current, overdraft ok
        ts.withdraw(self.card, current, Decimal("40000"))
        ts.withdraw(self.card, current, Decimal("40000"))
        with self.assertRaises(DailyLimitExceededError):
            ts.withdraw(self.card, current, Decimal("25000"))

    def test_insufficient_atm_cash(self):
        empty_cash = CashManager(initial_stock={500: 1})
        ts = TransactionService(self.bank, empty_cash, self.audit)
        with self.assertRaises(InsufficientATMFundsError):
            ts.withdraw(self.card, self.account, Decimal("5000"))

    def test_unsupported_denomination(self):
        odd_cash = CashManager(initial_stock={5000: 10})
        ts = TransactionService(self.bank, odd_cash, self.audit)
        with self.assertRaises(UnsupportedDenominationError):
            ts.withdraw(self.card, self.account, Decimal("2500"))
            # 2500 can actually be made with 0*5000... remainder 2500 not divisible -> error
            # NOTE: with only 5000 notes, 2500 cannot be formed exactly.


if __name__ == "__main__":
    unittest.main()
