"""
Sample/demo data so the application can be tested immediately.

TEST CREDENTIALS (demo only — never real credentials):
    Card number : 4111 1111 1111 1234   PIN: 4581
    Card number : 4111 1111 1111 5678   PIN: 2468   (this card's PIN is
                                                       intentionally wrong on
                                                       first 2 tries in demos)
"""
from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

from models.account import SavingsAccount, CurrentAccount
from models.bank import Bank
from models.card import Card
from models.customer import Customer
from services.security_service import SecurityService


def seed_bank(database=None) -> Bank:
    bank = Bank()

    ahmed = Customer(customer_id="CUST001", name="Ahmed Khan")
    bank.register_customer(ahmed)

    savings = SavingsAccount(
        account_id="ACC-SAV-2345", account_number="00112233332345",
        owner_id=ahmed.customer_id, balance=Decimal("75000"),
    )
    current = CurrentAccount(
        account_id="ACC-CUR-5678", account_number="00112233335678",
        owner_id=ahmed.customer_id, balance=Decimal("120000"),
    )
    bank.register_account(savings)
    bank.register_account(current)

    card1 = Card(
        card_id="CARD-0001", card_number="4111111111111234",
        owner_id=ahmed.customer_id,
        linked_account_ids=[savings.account_id, current.account_id],
        pin_hash="", pin_salt="", expiry=date.today() + timedelta(days=365 * 3),
    )
    SecurityService.set_pin(card1, "4581")
    bank.register_card(card1)

    fatima = Customer(customer_id="CUST002", name="Fatima Noor")
    bank.register_customer(fatima)
    savings2 = SavingsAccount(
        account_id="ACC-SAV-9911", account_number="00112233339911",
        owner_id=fatima.customer_id, balance=Decimal("15000"),
    )
    bank.register_account(savings2)
    card2 = Card(
        card_id="CARD-0002", card_number="4111111111115678",
        owner_id=fatima.customer_id,
        linked_account_ids=[savings2.account_id],
        pin_hash="", pin_salt="", expiry=date.today() + timedelta(days=365 * 2),
    )
    SecurityService.set_pin(card2, "2468")
    bank.register_card(card2)

    if database:
        for c in bank.customers.values():
            database.save_customer(c)
        for a in bank.accounts.values():
            database.save_account(a)
        for c in bank.cards.values():
            database.save_card(c)

    return bank
