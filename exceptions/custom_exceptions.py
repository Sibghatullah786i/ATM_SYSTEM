"""
Custom exception hierarchy for the ATM Management System.

Every business-rule failure raises a specific, named exception rather than a
generic ValueError/Exception. GUI code catches these and converts them into
user-friendly dialogs (see gui/widgets.py -> show_error_dialog).
"""


class ATMException(Exception):
    """Base class for all ATM-related exceptions."""

    def __init__(self, message: str, details: dict | None = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}


class InvalidPINError(ATMException):
    """Raised when a supplied PIN does not match the stored PIN hash."""
    pass


class WeakPINError(ATMException):
    """Raised when a new PIN fails strength validation (e.g. '1234', '0000')."""
    pass


class CardBlockedError(ATMException):
    """Raised when a transaction is attempted on a BLOCKED card."""
    pass


class CardExpiredError(ATMException):
    """Raised when a transaction is attempted on an EXPIRED card."""
    pass


class InsufficientBalanceError(ATMException):
    """Raised when an account does not have enough available funds."""
    pass


class InsufficientATMFundsError(ATMException):
    """Raised when the ATM's physical cash cannot cover a withdrawal."""
    pass


class InvalidAmountError(ATMException):
    """Raised for non-positive amounts, or amounts outside min/max transaction rules."""
    pass


class AccountInactiveError(ATMException):
    """Raised when a transaction is attempted on a non-ACTIVE account."""
    pass


class DailyLimitExceededError(ATMException):
    """Raised when a withdrawal/transfer would exceed the customer's daily limit."""
    pass


class InvalidAccountError(ATMException):
    """Raised when an account number/reference cannot be resolved."""
    pass


class SessionExpiredError(ATMException):
    """Raised when an action is attempted on a session that has timed out."""
    pass


class UnsupportedDenominationError(ATMException):
    """Raised when a requested amount cannot be broken into available denominations."""
    pass
