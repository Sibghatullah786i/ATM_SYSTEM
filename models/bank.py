"""
Bank — the aggregate root that owns customers, cards and accounts in memory
and mirrors changes to the persistence layer (data.database.Database).

This keeps model classes (Account, Card, Customer, Transaction) free of any
knowledge of SQL — a clean separation between the OOP domain layer and storage.
"""
from __future__ import annotations

from decimal import Decimal

from exceptions import InvalidAccountError
from models.account import SavingsAccount, CurrentAccount
from models.card import Card
from models.customer import Customer


class Bank:
    def __init__(self, name: str = "Zenith National Bank"):
        self.name = name
        self.customers: dict[str, Customer] = {}
        self.cards: dict[str, Card] = {}
        self.accounts: dict[str, "SavingsAccount | CurrentAccount"] = {}

    # ---- lookups --------------------------------------------------------
    def get_customer(self, customer_id: str) -> Customer:
        customer = self.customers.get(customer_id)
        if not customer:
            raise InvalidAccountError(f"Unknown customer: {customer_id}")
        return customer

    def get_card_by_number(self, card_number: str) -> Card | None:
        for card in self.cards.values():
            if card.card_number == card_number:
                return card
        return None

    def get_account(self, account_id: str):
        account = self.accounts.get(account_id)
        if not account:
            raise InvalidAccountError(f"Unknown account: {account_id}")
        return account

    def get_account_by_number(self, account_number: str):
        for acc in self.accounts.values():
            if acc.account_number == account_number:
                return acc
        raise InvalidAccountError(f"No account found with number ending {account_number[-4:]}")

    def accounts_for_customer(self, customer_id: str):
        customer = self.get_customer(customer_id)
        return [self.accounts[aid] for aid in customer.account_ids if aid in self.accounts]

    def cards_for_customer(self, customer_id: str):
        customer = self.get_customer(customer_id)
        return [self.cards[cid] for cid in customer.card_ids if cid in self.cards]

    # ---- registration -----------------------------------------------------
    def register_customer(self, customer: Customer) -> None:
        self.customers[customer.customer_id] = customer

    def register_account(self, account) -> None:
        self.accounts[account.account_id] = account
        customer = self.customers.get(account.owner_id)
        if customer:
            customer.add_account(account.account_id)

    def register_card(self, card: Card) -> None:
        self.cards[card.card_id] = card
        customer = self.customers.get(card.owner_id)
        if customer:
            customer.add_card(card.card_id)
