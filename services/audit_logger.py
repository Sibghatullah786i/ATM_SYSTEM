"""
AuditLogger — records security-relevant events. Never logs a plaintext PIN.
Backed by the Database when available; falls back to an in-memory list so the
service also works stand-alone (e.g. in unit tests).
"""
from __future__ import annotations

import uuid
from datetime import datetime

EVENT_TYPES = (
    "LOGIN_SUCCESS", "LOGIN_FAILED", "CARD_BLOCKED", "PIN_CHANGED",
    "WITHDRAWAL", "DEPOSIT", "TRANSFER", "ACCOUNT_LOCKED",
    "SESSION_EXPIRED", "LOGOUT", "CARD_UNBLOCKED", "CASH_REFILLED",
)


class AuditEvent:
    def __init__(self, event_type: str, status: str, description: str,
                 reference: str | None = None):
        if event_type not in EVENT_TYPES:
            raise ValueError(f"Unknown audit event type: {event_type}")
        self.event_id = f"EVT-{uuid.uuid4().hex[:8].upper()}"
        self.timestamp = datetime.now()
        self.event_type = event_type
        self.status = status
        self.description = description
        self.reference = reference  # customer/card reference, never a PIN

    def to_dict(self) -> dict:
        return {
            "event_id": self.event_id,
            "timestamp": self.timestamp.isoformat(),
            "event_type": self.event_type,
            "status": self.status,
            "description": self.description,
            "reference": self.reference,
        }


class AuditLogger:
    def __init__(self, database=None):
        self._database = database
        self._memory_log: list[AuditEvent] = []

    def log(self, event_type: str, status: str, description: str,
             reference: str | None = None) -> AuditEvent:
        event = AuditEvent(event_type, status, description, reference)
        self._memory_log.append(event)
        if self._database is not None:
            self._database.save_audit_event(event)
        return event

    def recent(self, limit: int = 50) -> list[AuditEvent]:
        return list(reversed(self._memory_log))[:limit]
