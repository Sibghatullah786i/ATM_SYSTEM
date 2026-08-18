"""
TransactionService — the single place that orchestrates deposits, withdrawals
and transfers: validates input, checks account/card state, checks daily
limits, checks ATM cash, applies fees, mutates balances via the account's own
controlled methods, creates Transaction records, and writes audit log entries.

GUI code should NEVER touch an Account's balance directly — it always goes
through this service.
"""
from __future__ import annotations

from decimal import Decimal

from exceptions import CardBlockedError, CardExpiredError, InvalidAccountError
from models.transaction import DepositTransaction, WithdrawalTransaction, TransferTransaction
from services.cash_manager import CashManager
from services.limit_manager import LimitManager
from services.audit_logger import AuditLogger
from models.bank import Bank


class TransactionService:
    def __init__(self, bank: Bank, cash_manager: CashManager, audit_logger: AuditLogger):
        self.bank = bank
        self.cash_manager = cash_manager
        self.audit_logger = audit_logger
        self.limits = LimitManager
        # in-memory ledger; mirrored to DB by callers that have one
        self.transactions: list = []

    # ---- shared guard ----------------------------------------------------
    def _ensure_card_usable(self, card) -> None:
        if card.status == "BLOCKED":
            raise CardBlockedError("This card is blocked and cannot perform transactions.")
        if card.status == "EXPIRED" or card.is_expired():
            raise CardExpiredError("This card has expired and cannot perform transactions.")

    # ---- deposit -----------------------------------------------------------
    def deposit(self, card, account, amount: Decimal) -> DepositTransaction:
        self._ensure_card_usable(card)
        amount = Decimal(amount)
        self.limits.validate_deposit_amount(amount)
        account.ensure_active()

        account.deposit(amount)
        txn = DepositTransaction(account_id=account.account_id, amount=amount)
        self.transactions.append(txn)
        self.audit_logger.log(
            "DEPOSIT", "SUCCESS",
            f"Deposit of Rs. {amount:,} to {account.masked_account_number}.",
            reference=account.masked_account_number,
        )
        return txn

    # ---- withdrawal --------------------------------------------------------
    def withdraw(self, card, account, amount: Decimal) -> tuple[WithdrawalTransaction, dict]:
        self._ensure_card_usable(card)
        amount = Decimal(amount)
        self.limits.validate_withdrawal_amount(amount)
        account.ensure_active()
        self.limits.check_daily_withdrawal_limit(account, amount)

        fee = self.limits.WITHDRAWAL_FEE
        total_deduction = amount + fee

        if total_deduction > account.available_balance():
            from exceptions import InsufficientBalanceError
            raise InsufficientBalanceError(
                "Insufficient balance to cover the withdrawal and fee.",
                details={
                    "available": str(account.available_balance()),
                    "requested": str(total_deduction),
                },
            )
        if amount > account.calculate_withdrawal_limit():
            from exceptions import InsufficientBalanceError
            raise InsufficientBalanceError(
                f"This account allows a maximum of Rs. {account.calculate_withdrawal_limit():,} "
                f"per withdrawal."
            )

        # Reserve cash BEFORE mutating the balance, so a cash failure never
        # leaves the account debited.
        dispense_plan = self.cash_manager.plan_dispense(int(amount))

        account.withdraw(total_deduction)
        account.register_withdrawal(amount)
        self.cash_manager.dispense(int(amount))

        txn = WithdrawalTransaction(account_id=account.account_id, amount=amount, fee=fee)
        self.transactions.append(txn)
        self.audit_logger.log(
            "WITHDRAWAL", "SUCCESS",
            f"Withdrawal of Rs. {amount:,} (+Rs. {fee} fee) from {account.masked_account_number}.",
            reference=account.masked_account_number,
        )
        return txn, dispense_plan

    # ---- transfer ------------------------------------------------------
    def transfer(self, card, from_account, to_account_number: str, amount: Decimal):
        self._ensure_card_usable(card)
        amount = Decimal(amount)
        self.limits.validate_transfer_amount(amount)
        from_account.ensure_active()

        to_account = self.bank.get_account_by_number(to_account_number)
        if to_account.account_id == from_account.account_id:
            raise InvalidAccountError("You cannot transfer to the same account.")
        to_account.ensure_active()

        self.limits.check_daily_transfer_limit(from_account, amount)

        fee = self.limits.TRANSFER_FEE
        total_deduction = amount + fee
        if total_deduction > from_account.available_balance():
            from exceptions import InsufficientBalanceError
            raise InsufficientBalanceError(
                "Insufficient balance to cover the transfer and fee.",
                details={
                    "available": str(from_account.available_balance()),
                    "requested": str(total_deduction),
                },
            )

        from_account.withdraw(total_deduction)
        from_account.register_transfer(amount)
        to_account.deposit(amount)

        debit_txn = TransferTransaction(
            account_id=from_account.account_id, amount=amount, direction="DEBIT",
            counterparty_account_id=to_account.account_id, fee=fee,
        )
        credit_txn = TransferTransaction(
            account_id=to_account.account_id, amount=amount, direction="CREDIT",
            counterparty_account_id=from_account.account_id, fee=Decimal("0"),
            linked_transaction_id=debit_txn.transaction_id,
        )
        self.transactions.extend([debit_txn, credit_txn])
        self.audit_logger.log(
            "TRANSFER", "SUCCESS",
            f"Transfer of Rs. {amount:,} from {from_account.masked_account_number} "
            f"to {to_account.masked_account_number}.",
            reference=from_account.masked_account_number,
        )
        return debit_txn, credit_txn

    # ---- reads ------------------------------------------------------------
    def history_for_account(self, account_id: str):
        return [t for t in self.transactions if self._touches_account(t, account_id)]

    def mini_statement(self, account_id: str, count: int = 5):
        history = sorted(self.history_for_account(account_id), key=lambda t: t.timestamp, reverse=True)
        return history[:count]

    @staticmethod
    def _touches_account(txn, account_id: str) -> bool:
        if isinstance(txn, TransferTransaction):
            return txn.account_id == account_id
        return txn.account_id == account_id
