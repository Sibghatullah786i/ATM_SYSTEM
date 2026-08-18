"""
Transaction hierarchy demonstrating ABSTRACTION and INHERITANCE.

Transaction is the abstract base. DepositTransaction, WithdrawalTransaction
and TransferTransaction each add their own fields while sharing the common
id/amount/timestamp/status contract.
"""
from __future__ import annotations

import uuid
from abc import ABC, abstractmethod
from datetime import datetime
from decimal import Decimal

TRANSACTION_STATUSES = ("SUCCESS", "FAILED", "PENDING")


def new_transaction_id() -> str:
    return f"TXN-{uuid.uuid4().hex[:8].upper()}"


class Transaction(ABC):
    """Abstract base class for all transaction types."""

    def __init__(self, account_id: str, amount: Decimal, fee: Decimal = Decimal("0"),
                 status: str = "SUCCESS", transaction_id: str | None = None,
                 timestamp: datetime | None = None):
        self._transaction_id = transaction_id or new_transaction_id()
        self._account_id = account_id
        self._amount = Decimal(amount)
        self._fee = Decimal(fee)
        self._status = status
        self._timestamp = timestamp or datetime.now()

    @property
    def transaction_id(self) -> str:
        return self._transaction_id

    @property
    def account_id(self) -> str:
        return self._account_id

    @property
    def amount(self) -> Decimal:
        return self._amount

    @property
    def fee(self) -> Decimal:
        return self._fee

    @property
    def status(self) -> str:
        return self._status

    @property
    def timestamp(self) -> datetime:
        return self._timestamp

    @property
    @abstractmethod
    def type_name(self) -> str:
        """e.g. 'Deposit', 'Withdrawal', 'Transfer'."""
        raise NotImplementedError

    @abstractmethod
    def signed_amount(self) -> Decimal:
        """Amount as it should be displayed in a statement: +ve for credit, -ve for debit."""
        raise NotImplementedError

    def to_dict(self) -> dict:
        return {
            "transaction_id": self._transaction_id,
            "account_id": self._account_id,
            "type": self.type_name,
            "amount": str(self._amount),
            "fee": str(self._fee),
            "status": self._status,
            "timestamp": self._timestamp.isoformat(),
            "signed_amount": str(self.signed_amount()),
        }

    def __repr__(self) -> str:
        return f"<{self.type_name} {self._transaction_id} {self.signed_amount()} {self._status}>"


class DepositTransaction(Transaction):
    @property
    def type_name(self) -> str:
        return "Deposit"

    def signed_amount(self) -> Decimal:
        return self._amount


class WithdrawalTransaction(Transaction):
    @property
    def type_name(self) -> str:
        return "Withdrawal"

    def signed_amount(self) -> Decimal:
        return -(self._amount + self._fee)


class TransferTransaction(Transaction):
    """A transfer produces TWO ledger entries (debit + credit); this class
    represents ONE leg of the transfer. TransactionService creates a matching
    pair — one on the sender's account, one on the receiver's."""

    def __init__(self, account_id: str, amount: Decimal, direction: str,
                 counterparty_account_id: str, fee: Decimal = Decimal("0"),
                 status: str = "SUCCESS", transaction_id: str | None = None,
                 timestamp: datetime | None = None, linked_transaction_id: str | None = None):
        super().__init__(account_id, amount, fee, status, transaction_id, timestamp)
        if direction not in ("DEBIT", "CREDIT"):
            raise ValueError("direction must be DEBIT or CREDIT")
        self._direction = direction
        self._counterparty_account_id = counterparty_account_id
        self._linked_transaction_id = linked_transaction_id

    @property
    def type_name(self) -> str:
        return "Transfer"

    @property
    def direction(self) -> str:
        return self._direction

    @property
    def counterparty_account_id(self) -> str:
        return self._counterparty_account_id

    @property
    def linked_transaction_id(self) -> str | None:
        return self._linked_transaction_id

    def signed_amount(self) -> Decimal:
        if self._direction == "DEBIT":
            return -(self._amount + self._fee)
        return self._amount
