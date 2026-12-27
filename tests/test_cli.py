import pytest

from warikan.cli import main


@pytest.fixture
def run(tmp_path, capsys):
    def _run(text):
        path = tmp_path / "expenses.csv"
        path.write_text(text, encoding="utf-8")
        code = main([str(path)])
        return code, capsys.readouterr()

    return _run


def test_prints_transfers(run):
    code, output = run("payer,amount,participants\nAki,3000,Aki; Ben\n")
    assert code == 0
    assert output.out == "Ben -> Aki: 1,500 yen\n"


def test_nothing_to_settle(run):
    code, output = run("payer,amount,participants\nAki,3000,Aki\n")
    assert code == 0
    assert output.out == "Nothing to settle\n"


def test_reports_invalid_amount(run):
    code, output = run("payer,amount,participants\nAki,abc,Aki;Ben\n")
    assert code == 1
    assert output.err.startswith("error:")


def test_reports_missing_column(run):
    code, output = run("payer,amount\nAki,100\n")
    assert code == 1
    assert "participants" in output.err


def test_reports_missing_file(tmp_path, capsys):
    assert main([str(tmp_path / "missing.csv")]) == 1
    assert capsys.readouterr().err.startswith("error:")
