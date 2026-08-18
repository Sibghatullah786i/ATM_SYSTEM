"""
CashManager — tracks the ATM's physical cash denominations and works out
whether/how a requested amount can actually be dispensed.
"""
from __future__ import annotations

from decimal import Decimal

from exceptions import InsufficientATMFundsError, UnsupportedDenominationError

DEFAULT_DENOMINATIONS = [5000, 1000, 500]


class CashManager:
    def __init__(self, initial_stock: dict[int, int] | None = None):
        # Highest denomination first so the greedy dispense algorithm prefers big notes.
        self._stock: dict[int, int] = initial_stock or {5000: 10, 1000: 30, 500: 20}

    @property
    def stock(self) -> dict[int, int]:
        return dict(sorted(self._stock.items(), reverse=True))

    def total_cash(self) -> int:
        return sum(denom * count for denom, count in self._stock.items())

    def plan_dispense(self, amount: int) -> dict[int, int]:
        """Greedy denomination breakdown. Raises if amount can't be made
        exactly from available notes, or if there isn't enough total cash."""
        if amount <= 0:
            raise ValueError("Amount must be positive.")
        if amount > self.total_cash():
            raise InsufficientATMFundsError(
                "ATM does not have enough cash to complete this withdrawal.",
                details={"requested": amount, "available": self.total_cash()},
            )
        remaining = amount
        plan: dict[int, int] = {}
        for denom in sorted(self._stock.keys(), reverse=True):
            available = self._stock[denom]
            if available <= 0:
                continue
            needed = remaining // denom
            use = min(needed, available)
            if use > 0:
                plan[denom] = use
                remaining -= use * denom
        if remaining != 0:
            raise UnsupportedDenominationError(
                f"Rs. {amount:,} cannot be dispensed with the ATM's current denominations. "
                f"Please try a different amount.",
            )
        return plan

    def can_dispense(self, amount: int) -> bool:
        try:
            self.plan_dispense(amount)
            return True
        except Exception:
            return False

    def dispense(self, amount: int) -> dict[int, int]:
        plan = self.plan_dispense(amount)
        for denom, count in plan.items():
            self._stock[denom] -= count
        return plan

    def refill(self, denom: int, count: int) -> None:
        if count < 0:
            raise ValueError("Refill count cannot be negative.")
        self._stock[denom] = self._stock.get(denom, 0) + count
