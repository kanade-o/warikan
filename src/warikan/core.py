"""The calculations: splitting, balances and settlement."""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass


@dataclass(frozen=True)
class Expense:
    """One payment made by `payer` on behalf of `participants`."""

    payer: str
    amount: int
    participants: tuple[str, ...]


@dataclass(frozen=True)
class Transfer:
    """A payment that settles a debt."""

    debtor: str
    creditor: str
    amount: int


def split(amount: int, people: int) -> list[int]:
    """Split an amount into whole-yen shares that add up to it exactly.

    The first people pay one yen more when it does not divide evenly.

    >>> split(1000, 3)
    [334, 333, 333]
    """
    if amount <= 0:
        raise ValueError("amount must be positive")
    if people <= 0:
        raise ValueError("at least one participant is required")
    share, remainder = divmod(amount, people)
    return [share + 1] * remainder + [share] * (people - remainder)


def balances(expenses: Iterable[Expense]) -> dict[str, int]:
    """Return each person's balance; positive means they should receive money.

    >>> balances([Expense("Aki", 1000, ("Aki", "Ben"))])
    {'Aki': 500, 'Ben': -500}
    """
    result: dict[str, int] = {}
    for expense in expenses:
        shares = split(expense.amount, len(expense.participants))
        result[expense.payer] = result.get(expense.payer, 0) + expense.amount
        for person, share in zip(expense.participants, shares, strict=True):
            result[person] = result.get(person, 0) - share
    return result


def settle(balance: Mapping[str, int]) -> list[Transfer]:
    """Return transfers that bring every balance to zero.

    >>> settle({"Aki": 500, "Ben": -500})
    [Transfer(debtor='Ben', creditor='Aki', amount=500)]
    """
    if sum(balance.values()) != 0:
        raise ValueError("balances must add up to zero")
    creditors = [[name, value] for name, value in balance.items() if value > 0]
    debtors = [[name, -value] for name, value in balance.items() if value < 0]
    transfers = []
    while creditors and debtors:
        creditor, debtor = creditors[0], debtors[0]
        amount = min(creditor[1], debtor[1])
        transfers.append(Transfer(debtor[0], creditor[0], amount))
        creditor[1] -= amount
        debtor[1] -= amount
        if creditor[1] == 0:
            creditors.pop(0)
        if debtor[1] == 0:
            debtors.pop(0)
    return transfers
