from shipping import shipping_fee

def test_small_order():
    """Test that an order total of 499 incurs the expected shipping fee of 40."""
    assert shipping_fee(499) == 40
