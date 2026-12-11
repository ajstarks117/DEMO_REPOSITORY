from calculator import divide


def test_normal_division():
    assert divide(10, 2) == 5


def test_zero_division():
    assert divide(10, 0) is None