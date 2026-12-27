import pytest

from warikan import Expense, Transfer, balances, settle, split


@pytest.mark.parametrize(
    ("amount", "people", "expected"),
    [
        (900, 3, [300, 300, 300]),
        (1000, 3, [334, 333, 333]),
        (1001, 3, [334, 334, 333]),
        (2, 3, [1, 1, 0]),
    ],
)
def test_split(amount, people, expected):
    assert split(amount, people) == expected
    assert sum(expected) == amount


@pytest.mark.parametrize(("amount", "people"), [(0, 2), (-1, 2), (100, 0)])
def test_split_rejects_invalid_input(amount, people):
    with pytest.raises(ValueError):
        split(amount, people)


def test_payer_does_not_have_to_participate():
    assert balances([Expense("Aki", 600, ("Ben", "Chie"))]) == {
        "Aki": 600,
        "Ben": -300,
        "Chie": -300,
    }


def test_balances_add_up_to_zero_with_remainders():
    expenses = [
        Expense("Aki", 1000, ("Aki", "Ben", "Chie")),
        Expense("Ben", 500, ("Aki", "Ben", "Chie")),
    ]
    assert sum(balances(expenses).values()) == 0


def test_settle_with_several_creditors_and_debtors():
    assert settle({"Aki": 500, "Ben": 300, "Chie": -600, "Dai": -200}) == [
        Transfer("Chie", "Aki", 500),
        Transfer("Chie", "Ben", 100),
        Transfer("Dai", "Ben", 200),
    ]


def test_settle_nothing():
    assert settle({"Aki": 0}) == []


def test_settle_rejects_unbalanced_input():
    with pytest.raises(ValueError):
        settle({"Aki": 100})
