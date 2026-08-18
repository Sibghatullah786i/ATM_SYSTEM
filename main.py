#!/usr/bin/env python3
"""
Advanced ATM Management System — entry point.

Run with:
    python3 main.py

A demo customer, cards, and accounts are seeded automatically on launch
(see data/seed_data.py for demo credentials). This wires the GUI layer to
the services layer to the models/persistence layers, per the required
architecture:

    GUI -> Services -> Business Logic / Models -> Database / Storage
"""
from gui.app import ATMApp


def main():
    app = ATMApp()
    app.mainloop()


if __name__ == "__main__":
    main()
