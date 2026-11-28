import pytest
from limits import accept_amount

@pytest.mark.parametrize('amount', [1, 50, 100])
def test_accepts_valid_amount(amount):
    assert accept_amount(amount) == amount

@pytest.mark.parametrize('amount', [0, 101, -1, True, '5'])
def test_rejects_invalid_amount(amount):
    with pytest.raises(ValueError, match='amount outside'):
        accept_amount(amount)
