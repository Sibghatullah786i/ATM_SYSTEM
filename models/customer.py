"""Customer model — a simple aggregate of identity + linked account/card ids."""
from __future__ import annotations


class Customer:
    def __init__(self, customer_id: str, name: str, account_ids: list[str] | None = None,
                 card_ids: list[str] | None = None):
        self._customer_id = customer_id
        self._name = name
        self._account_ids = list(account_ids or [])
        self._card_ids = list(card_ids or [])

    @property
    def customer_id(self) -> str:
        return self._customer_id

    @property
    def name(self) -> str:
        return self._name

    @property
    def account_ids(self) -> list[str]:
        return list(self._account_ids)

    @property
    def card_ids(self) -> list[str]:
        return list(self._card_ids)

    def add_account(self, account_id: str) -> None:
        if account_id not in self._account_ids:
            self._account_ids.append(account_id)

    def add_card(self, card_id: str) -> None:
        if card_id not in self._card_ids:
            self._card_ids.append(card_id)

    def __repr__(self) -> str:
        return f"<Customer {self._customer_id} {self._name}>"
