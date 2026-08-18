"""
SessionManager — tracks the single active ATM session (a real ATM only ever
serves one customer at a time) and enforces an inactivity timeout.
"""
from __future__ import annotations

import math
import uuid
from datetime import datetime, timedelta

from exceptions import SessionExpiredError

SESSION_TIMEOUT_SECONDS = 120  # 2 minutes of inactivity, per spec


class Session:
    def __init__(self, card_id: str, customer_id: str, timeout_seconds: int = SESSION_TIMEOUT_SECONDS):
        self.session_id = f"SESS-{uuid.uuid4().hex[:8].upper()}"
        self.card_id = card_id
        self.customer_id = customer_id
        self.login_time = datetime.now()
        self.last_activity = datetime.now()
        self.timeout_seconds = timeout_seconds
        self.status = "ACTIVE"
        self.active_account_id: str | None = None

    def touch(self) -> None:
        self.last_activity = datetime.now()

    def seconds_remaining(self) -> int:
        elapsed = (datetime.now() - self.last_activity).total_seconds()
        return max(0, math.ceil(self.timeout_seconds - elapsed))

    def is_expired(self) -> bool:
        return self.seconds_remaining() <= 0

    def end(self, reason: str = "LOGOUT") -> None:
        self.status = reason


class SessionManager:
    def __init__(self):
        self._session: Session | None = None

    @property
    def current(self) -> Session | None:
        return self._session

    def start(self, card_id: str, customer_id: str) -> Session:
        self._session = Session(card_id, customer_id)
        return self._session

    def touch(self) -> None:
        if self._session:
            self._session.touch()

    def ensure_valid(self) -> Session:
        if not self._session or self._session.status != "ACTIVE":
            raise SessionExpiredError("No active session. Please authenticate again.")
        if self._session.is_expired():
            self._session.end("EXPIRED")
            raise SessionExpiredError("For your security, please authenticate again.")
        return self._session

    def end(self, reason: str = "LOGOUT") -> None:
        if self._session:
            self._session.end(reason)
        self._session = None
