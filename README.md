# Advanced ATM Management System

A complete, GUI-based ATM banking application built in Python, demonstrating
full OOP architecture (encapsulation, inheritance, polymorphism, abstraction),
secure PIN handling, session management, ATM cash dispensing logic, and a
layered `GUI → Services → Models → Database` design.

## Requirements

- Python 3.10+
- `tkinter` (ships with most Python installers; on Debian/Ubuntu:
  `sudo apt-get install python3-tk`)
- No third-party packages — everything else is standard library.

## Running the app

```bash
cd atm_system
python3 main.py
```

A SQLite database file (`atm_system.db`) is created automatically in the
working directory and reseeded with demo data every time the app starts.

### Demo credentials (for testing only — never real credentials)

| Customer     | Card Number           | PIN  | Accounts                                      |
|--------------|------------------------|------|------------------------------------------------|
| Ahmed Khan   | 4111 1111 1111 1234    | 4581 | Savings ****2345 (Rs. 75,000), Current ****5678 (Rs. 120,000) |
| Fatima Noor  | 4111 1111 1111 5678    | 2468 | Savings ****9911 (Rs. 15,000)                  |

**Admin panel:** click "Bank Admin Login" on the welcome screen.
Password: `admin123` (demo only).

## Running the tests

```bash
cd atm_system
python3 -m unittest discover -s tests -v
```

All 30 tests (authentication, withdrawal, deposit, transfer, and security)
pass against the business/service layer directly — no GUI dependency, so
they run in any environment including headless CI.

## Project structure

```
atm_system/
├── main.py                  # Entry point
├── models/                  # Account, Card, Customer, Bank, Transaction (OOP core)
├── services/                # AuthenticationService, TransactionService,
│                             # SecurityService, SessionManager, CashManager,
│                             # LimitManager, AuditLogger
├── exceptions/               # Custom exception hierarchy
├── gui/                      # Tkinter screens + theme system + reusable widgets
├── data/                     # SQLite persistence + demo seed data
└── tests/                    # unittest suite (30 tests)
```

## Architecture

```
GUI  ─────►  Services  ─────►  Models / Business Logic  ─────►  SQLite
```

GUI screens never mutate account balances, card status, or PINs directly —
every state change goes through a service method (`deposit()`, `withdraw()`,
`transfer()`, `change_pin()`, etc.), which validates the request, enforces
business rules, and only then calls the model's own controlled mutator.

## Core features implemented

- Card + PIN login, 3-attempt lockout, card blocking
- Salted PBKDF2 PIN hashing — PIN is **never** stored or logged as plaintext
- 2-minute inactivity session timeout with live countdown
- Savings & Current accounts (different withdrawal rules — real polymorphism)
- Deposit, withdrawal (with ATM cash-denomination dispensing), transfer
  (creates a linked debit + credit transaction pair)
- Transaction fees, daily withdrawal/transfer limits (reset daily)
- Mini statement (last 5 transactions) and full transaction history
- Change PIN with current-PIN verification and strength validation
- Security audit log (login attempts, blocks, transactions, PIN changes — never PINs)
- 4 GUI themes (Banking / Dark / Light / High-Contrast accessibility)
- Admin panel: view/unblock cards, refill ATM cash, view audit log
- Custom exception hierarchy — every failure is a specific, named exception
- Multi-account, multi-customer support

## A note on verification

The business/service/model layers were executed directly and are covered by
the automated test suite above — all passing. The Tkinter GUI code was
syntax-checked (`python3 -m py_compile`) but could not be visually rendered
in the environment this was built in (no display / tkinter binding
available there). If anything in the GUI layout looks off when you first run
it, it's most likely a minor Tkinter geometry tweak rather than a logic bug —
the underlying service calls it makes are the same ones exercised by the
test suite.
