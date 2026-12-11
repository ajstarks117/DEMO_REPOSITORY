from shipping import shipping_fee


def test_small_order():
    assert shipping_fee(499) == 40


def test_free_shipping_threshold():
    assert shipping_fee(500) == 0
