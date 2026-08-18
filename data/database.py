"""
SQLite persistence layer. Kept entirely separate from GUI code and from the
domain models — this module only knows how to read/write rows. All queries
are parameterized (never string-formatted) to avoid SQL injection.

PIN hashes (never plaintext PINs) are the only PIN-related data persisted.
"""
from __future__ import annotations

import sqlite3
from decimal import Decimal
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS customers (
    customer_id TEXT PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS accounts (
    account_id TEXT PRIMARY KEY,
    account_number TEXT UNIQUE NOT NULL,
    owner_id TEXT NOT NULL,
    account_type TEXT NOT NULL CHECK (account_type IN ('SAVINGS', 'CURRENT')),
    balance TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'ACTIVE',
    FOREIGN KEY (owner_id) REFERENCES customers(customer_id)
);

CREATE TABLE IF NOT EXISTS cards (
    card_id TEXT PRIMARY KEY,
    card_number TEXT UNIQUE NOT NULL,
    owner_id TEXT NOT NULL,
    linked_account_ids TEXT NOT NULL,
    pin_hash TEXT NOT NULL,
    pin_salt TEXT NOT NULL,
    expiry TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'ACTIVE',
    failed_attempts INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (owner_id) REFERENCES customers(customer_id)
);

CREATE TABLE IF NOT EXISTS transactions (
    transaction_id TEXT PRIMARY KEY,
    account_id TEXT NOT NULL,
    type TEXT NOT NULL,
    amount TEXT NOT NULL,
    fee TEXT NOT NULL DEFAULT '0',
    status TEXT NOT NULL,
    timestamp TEXT NOT NULL,
    counterparty_account_id TEXT,
    direction TEXT
);

CREATE TABLE IF NOT EXISTS atm_cash (
    denomination INTEGER PRIMARY KEY,
    count INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS audit_log (
    event_id TEXT PRIMARY KEY,
    timestamp TEXT NOT NULL,
    event_type TEXT NOT NULL,
    status TEXT NOT NULL,
    description TEXT NOT NULL,
    reference TEXT
);
"""


class Database:
    def __init__(self, path: str = "atm_system.db"):
        self.path = path
        self.conn = sqlite3.connect(self.path)
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.conn.executescript(SCHEMA)
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()

    def reset(self) -> None:
        cur = self.conn.cursor()
        for table in ("customers", "accounts", "cards", "transactions", "atm_cash", "audit_log"):
            cur.execute(f"DELETE FROM {table}")
        self.conn.commit()

    # ---- customers ----------------------------------------------------
    def save_customer(self, customer) -> None:
        self.conn.execute(
            "INSERT OR REPLACE INTO customers (customer_id, name) VALUES (?, ?)",
            (customer.customer_id, customer.name),
        )
        self.conn.commit()

    # ---- accounts -------------------------------------------------------
    def save_account(self, account) -> None:
        account_type = "SAVINGS" if account.account_type.startswith("Savings") else "CURRENT"
        self.conn.execute(
            """INSERT OR REPLACE INTO accounts
               (account_id, account_number, owner_id, account_type, balance, status)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (account.account_id, account.account_number, account.owner_id,
             account_type, str(account.balance), account.status),
        )
        self.conn.commit()

    # ---- cards ------------------------------------------------------------
    def save_card(self, card) -> None:
        self.conn.execute(
            """INSERT OR REPLACE INTO cards
               (card_id, card_number, owner_id, linked_account_ids, pin_hash, pin_salt,
                expiry, status, failed_attempts)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (card.card_id, card.card_number, card.owner_id,
             ",".join(card.linked_account_ids), card.pin_hash, card.pin_salt,
             card.expiry.isoformat(), card.status, card.failed_attempts),
        )
        self.conn.commit()

    # ---- transactions -------------------------------------------------
    def save_transaction(self, txn) -> None:
        counterparty = getattr(txn, "counterparty_account_id", None)
        direction = getattr(txn, "direction", None)
        self.conn.execute(
            """INSERT OR REPLACE INTO transactions
               (transaction_id, account_id, type, amount, fee, status, timestamp,
                counterparty_account_id, direction)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (txn.transaction_id, txn.account_id, txn.type_name, str(txn.amount),
             str(txn.fee), txn.status, txn.timestamp.isoformat(), counterparty, direction),
        )
        self.conn.commit()

    # ---- cash -----------------------------------------------------------
    def save_cash_stock(self, stock: dict[int, int]) -> None:
        cur = self.conn.cursor()
        for denom, count in stock.items():
            cur.execute(
                "INSERT OR REPLACE INTO atm_cash (denomination, count) VALUES (?, ?)",
                (denom, count),
            )
        self.conn.commit()

    def load_cash_stock(self) -> dict[int, int]:
        cur = self.conn.execute("SELECT denomination, count FROM atm_cash")
        return {row[0]: row[1] for row in cur.fetchall()}

    # ---- audit log ------------------------------------------------------
    def save_audit_event(self, event) -> None:
        self.conn.execute(
            """INSERT OR REPLACE INTO audit_log
               (event_id, timestamp, event_type, status, description, reference)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (event.event_id, event.timestamp.isoformat(), event.event_type,
             event.status, event.description, event.reference),
        )
        self.conn.commit()

    def load_audit_log(self, limit: int = 100):
        cur = self.conn.execute(
            "SELECT event_id, timestamp, event_type, status, description, reference "
            "FROM audit_log ORDER BY timestamp DESC LIMIT ?", (limit,)
        )
        return cur.fetchall()
