"""
Account hierarchy demonstrating ABSTRACTION, INHERITANCE, POLYMORPHISM and
ENCAPSULATION.

Account is an abstract base class. Balance, status and daily-usage counters
are all protected/encapsulated (prefixed with a single underscore) and can
only be changed through controlled methods (deposit/withdraw/lock/unlock),
never by direct attribute assignment from outside the class.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date
from decimal import Decimal

from exceptions import (
    AccountInactiveError,
    InsufficientBalanceError,
    InvalidAmountError,
)

ACCOUNT_STATUSES = ("ACTIVE", "INACTIVE", "BLOCKED")


class Account(ABC):
    """Abstract base class for all bank accounts."""

    def __init__(self, account_id: str, account_number: str, owner_id: str,
                 balance: Decimal = Decimal("0")):
        self._account_id = account_id
        self._account_number = account_number
        self._owner_id = owner_id
        self._balance = Decimal(balance)
        self._status = "ACTIVE"
        self._daily_withdrawn = Decimal("0")
        self._daily_transferred = Decimal("0")
        self._daily_reset_date = date.today()

    # ---- read-only encapsulated properties -----------------------------
    @property
    def account_id(self) -> str:
        return self._account_id

    @property
    def account_number(self) -> str:
        return self._account_number

    @property
    def masked_account_number(self) -> str:
        num = self._account_number
        return "*" * max(0, len(num) - 4) + num[-4:]

    @property
    def owner_id(self) -> str:
        return self._owner_id

    @property
    def balance(self) -> Decimal:
        return self._balance

    @property
    def status(self) -> str:
        return self._status

    @property
    @abstractmethod
    def account_type(self) -> str:
        """Human-readable account type, e.g. 'Savings Account'."""
        raise NotImplementedError

    # ---- polymorphic hooks (overridden by subclasses) -------------------
    @abstractmethod
    def calculate_withdrawal_limit(self) -> Decimal:
        """Per-transaction withdrawal ceiling. Differs by account type."""
        raise NotImplementedError

    @abstractmethod
    def available_balance(self) -> Decimal:
        """Funds actually available to withdraw (accounts for overdraft/min balance)."""
        raise NotImplementedError

    # ---- daily counters ---------------------------------------------------
    def _roll_daily_counters_if_needed(self) -> None:
        if self._daily_reset_date != date.today():
            self._daily_withdrawn = Decimal("0")
            self._daily_transferred = Decimal("0")
            self._daily_reset_date = date.today()

    @property
    def daily_withdrawn(self) -> Decimal:
        self._roll_daily_counters_if_needed()
        return self._daily_withdrawn

    @property
    def daily_transferred(self) -> Decimal:
        self._roll_daily_counters_if_needed()
        return self._daily_transferred

    def register_withdrawal(self, amount: Decimal) -> None:
        self._roll_daily_counters_if_needed()
        self._daily_withdrawn += amount

    def register_transfer(self, amount: Decimal) -> None:
        self._roll_daily_counters_if_needed()
        self._daily_transferred += amount

    # ---- status control -----------------------------------------------
    def set_status(self, status: str) -> None:
        if status not in ACCOUNT_STATUSES:
            raise ValueError(f"Invalid account status: {status}")
        self._status = status

    def ensure_active(self) -> None:
        if self._status != "ACTIVE":
            raise AccountInactiveError(
                f"Account {self.masked_account_number} is {self._status} and cannot "
                f"perform transactions.",
                details={"account_number": self.masked_account_number, "status": self._status},
            )

    # ---- controlled mutation of balance --------------------------------
    def deposit(self, amount: Decimal) -> None:
        if amount <= 0:
            raise InvalidAmountError("Deposit amount must be greater than zero.")
        self.ensure_active()
        self._balance += amount

    def withdraw(self, amount: Decimal) -> None:
        """Subclasses may extend this, but the balance mutation itself stays here
        so it can never be bypassed."""
        if amount <= 0:
            raise InvalidAmountError("Withdrawal amount must be greater than zero.")
        self.ensure_active()
        if amount > self.available_balance():
            raise InsufficientBalanceError(
                "Insufficient balance for this withdrawal.",
                details={"available": str(self.available_balance()), "requested": str(amount)},
            )
        self._balance -= amount

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} {self.masked_account_number} balance={self._balance}>"


class SavingsAccount(Account):
    """Savings account: enforces a minimum balance and a lower per-transaction cap."""

    MIN_BALANCE = Decimal("5000")
    MAX_WITHDRAWAL_PER_TXN = Decimal("50000")

    @property
    def account_type(self) -> str:
        return "Savings Account"

    def calculate_withdrawal_limit(self) -> Decimal:
        return self.MAX_WITHDRAWAL_PER_TXN

    def available_balance(self) -> Decimal:
        # Cannot withdraw below the minimum balance requirement.
        return max(Decimal("0"), self._balance - self.MIN_BALANCE)

    def withdraw(self, amount: Decimal) -> None:
        if amount > self.calculate_withdrawal_limit():
            raise InsufficientBalanceError(
                f"Savings accounts allow a maximum of Rs. {self.calculate_withdrawal_limit():,} "
                f"per withdrawal.",
            )
        super().withdraw(amount)


class CurrentAccount(Account):
    """Current account: supports an overdraft instead of a minimum balance."""

    OVERDRAFT_LIMIT = Decimal("50000")
    MAX_WITHDRAWAL_PER_TXN = Decimal("50000")

    @property
    def account_type(self) -> str:
        return "Current Account"

    def calculate_withdrawal_limit(self) -> Decimal:
        # Current accounts may draw down into the overdraft, so the effective
        # per-transaction ceiling is different from a savings account.
        return self.MAX_WITHDRAWAL_PER_TXN

    def available_balance(self) -> Decimal:
        return self._balance + self.OVERDRAFT_LIMIT

    def withdraw(self, amount: Decimal) -> None:
        if amount > self.calculate_withdrawal_limit():
            raise InsufficientBalanceError(
                f"Current accounts allow a maximum of Rs. {self.calculate_withdrawal_limit():,} "
                f"per withdrawal.",
            )
        super().withdraw(amount)
