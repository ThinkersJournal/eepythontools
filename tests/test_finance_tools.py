import pytest

from eepythontools.finance_tools import is_valid_cusip


@pytest.mark.parametrize("cusip", ["037833100", "38259P508", "68389X105", "68389x105"])
def test_valid(cusip):
    assert is_valid_cusip(cusip)


@pytest.mark.parametrize(
    "cusip", ["037833101", "03783310", "0378331000", "0378-3100", "03783310A"]
)
def test_invalid(cusip):
    assert not is_valid_cusip(cusip)
