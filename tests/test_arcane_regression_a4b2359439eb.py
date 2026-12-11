from shipping import shipping_fee


def test_free_shipping_threshold():
    """Test that orders of exactly 500 qualify for free shipping (fee is 0)."""
    assert shipping_fee(500) == 0
