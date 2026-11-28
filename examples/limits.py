def accept_amount(amount):
    if type(amount) is not int or amount < 1 or amount > 100:
        raise ValueError('amount outside 1..100')
    return amount
