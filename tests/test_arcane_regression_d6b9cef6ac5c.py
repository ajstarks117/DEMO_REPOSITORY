from shipping import shipping_fee

def test_shipping_fee_subtotal_499():
    """Regression test: An order amount of 499 should incur the 40 shipping fee."""
    assert shipping_fee(499) == 40
