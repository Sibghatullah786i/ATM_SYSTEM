"""
LimitManager — central place for the ATM's transaction-size and daily-usage
rules. Keeping these as named constants (rather than scattered magic numbers)
makes the business rules easy to audit and to reconfigure from Settings/Admin.
"""
from __future__ import annotations

from decimal import Decimal

from exceptions import DailyLimitExceededError, InvalidAmountError


class LimitManager:
    MIN_WITHDRAWAL = Decimal("500")
    MAX_WITHDRAWAL_PER_TXN = Decimal("50000")
    DAILY_WITHDRAWAL_LIMIT = Decimal("100000")
    DAILY_TRANSFER_LIMIT = Decimal("200000")

    WITHDRAWAL_FEE = Decimal("50")
    TRANSFER_FEE = Decimal("100")

    @classmethod
    def validate_withdrawal_amount(cls, amount: Decimal) -> None:
        if amount <= 0:
            raise InvalidAmountError("Amount must be greater than zero.")
        if amount % 1 != 0:
            raise InvalidAmountError("Withdrawal amount must be a whole number.")
        if amount < cls.MIN_WITHDRAWAL:
            raise InvalidAmountError(f"Minimum withdrawal is Rs. {cls.MIN_WITHDRAWAL:,}.")
        if amount > cls.MAX_WITHDRAWAL_PER_TXN:
            raise InvalidAmountError(
                f"Maximum withdrawal per transaction is Rs. {cls.MAX_WITHDRAWAL_PER_TXN:,}."
            )

    @classmethod
    def validate_deposit_amount(cls, amount: Decimal) -> None:
        if amount <= 0:
            raise InvalidAmountError("Deposit amount must be greater than zero.")

    @classmethod
    def validate_transfer_amount(cls, amount: Decimal) -> None:
        if amount <= 0:
            raise InvalidAmountError("Transfer amount must be greater than zero.")

    @classmethod
    def check_daily_withdrawal_limit(cls, account, amount: Decimal) -> None:
        if account.daily_withdrawn + amount > cls.DAILY_WITHDRAWAL_LIMIT:
            remaining = cls.DAILY_WITHDRAWAL_LIMIT - account.daily_withdrawn
            raise DailyLimitExceededError(
                f"This withdrawal exceeds your daily limit. Remaining today: Rs. {max(remaining, Decimal('0')):,}.",
                details={"remaining": str(max(remaining, Decimal('0')))},
            )

    @classmethod
    def check_daily_transfer_limit(cls, account, amount: Decimal) -> None:
        if account.daily_transferred + amount > cls.DAILY_TRANSFER_LIMIT:
            remaining = cls.DAILY_TRANSFER_LIMIT - account.daily_transferred
            raise DailyLimitExceededError(
                f"This transfer exceeds your daily limit. Remaining today: Rs. {max(remaining, Decimal('0')):,}.",
                details={"remaining": str(max(remaining, Decimal('0')))},
            )

    @classmethod
    def remaining_withdrawal_today(cls, account) -> Decimal:
        return max(Decimal("0"), cls.DAILY_WITHDRAWAL_LIMIT - account.daily_withdrawn)

    @classmethod
    def remaining_transfer_today(cls, account) -> Decimal:
        return max(Decimal("0"), cls.DAILY_TRANSFER_LIMIT - account.daily_transferred)
