from decimal import Decimal

import pytest

from order_engine import (
    CartItem,
    CouponError,
    InventoryError,
    Product,
    Store,
)


@pytest.fixture
def store():
    return Store(
        [
            Product(
                sku="BOOK",
                name="Textbook",
                price=Decimal("150.00"),
                stock=3,
            ),
            Product(
                sku="BAG",
                name="Backpack",
                price=Decimal("500.00"),
                stock=2,
            ),
            Product(
                sku="PEN",
                name="Pen",
                price=Decimal("20.00"),
                stock=10,
            ),
        ]
    )


def test_regular_order_total(store):
    order = store.summarize([CartItem("PEN", 2)])

    assert order.subtotal == Decimal("40.00")
    assert order.discount == Decimal("0.00")
    assert order.shipping == Decimal("40.00")
    assert order.total == Decimal("80.00")


def test_free_shipping(store):
    order = store.summarize([CartItem("BAG", 1)])

    assert order.shipping == Decimal("0.00")
    assert order.total == Decimal("500.00")


def test_coupon_above_minimum(store):
    order = store.summarize(
        [CartItem("BOOK", 2), CartItem("PEN", 1)],
        coupon_code="SAVE10",
    )

    assert order.subtotal == Decimal("320.00")
    assert order.discount == Decimal("32.00")
    assert order.total == Decimal("328.00")


def test_invalid_coupon_is_rejected(store):
    with pytest.raises(CouponError):
        store.summarize(
            [CartItem("BOOK", 1)],
            coupon_code="UNKNOWN",
        )


def test_quantity_above_stock_is_rejected(store):
    with pytest.raises(InventoryError):
        store.summarize([CartItem("BOOK", 4)])


def test_empty_cart_is_rejected(store):
    with pytest.raises(ValueError):
        store.summarize([])


def test_exact_available_stock_can_be_purchased(store):
    """Bug 1: all three available textbooks should be purchasable."""
    order = store.summarize([CartItem("BOOK", 3)])

    assert order.subtotal == Decimal("450.00")
    assert order.total == Decimal("490.00")


def test_coupon_works_at_exact_minimum(store):
    """Bug 2: SAVE10 should apply to an order of exactly 300.00."""
    order = store.summarize(
        [CartItem("BOOK", 2)],
        coupon_code="SAVE10",
    )

    assert order.subtotal == Decimal("300.00")
    assert order.discount == Decimal("30.00")
    assert order.total == Decimal("310.00")