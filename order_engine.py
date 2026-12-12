"""A small order-processing module for an ARCANE repair demonstration."""

from dataclasses import dataclass, field
from decimal import Decimal
from typing import Dict, List


Money = Decimal


@dataclass(frozen=True)
class Product:
    sku: str
    name: str
    price: Money
    stock: int


@dataclass(frozen=True)
class CartItem:
    sku: str
    quantity: int


@dataclass
class OrderSummary:
    subtotal: Money
    discount: Money
    shipping: Money
    total: Money
    items: List[CartItem] = field(default_factory=list)


class InventoryError(Exception):
    pass


class CouponError(Exception):
    pass


class Store:
    FREE_SHIPPING_THRESHOLD = Money("500.00")
    STANDARD_SHIPPING = Money("40.00")
    COUPON_MINIMUM = Money("300.00")
    COUPON_RATE = Money("0.10")

    def __init__(self, products: List[Product]):
        self.products: Dict[str, Product] = {
            product.sku: product for product in products
        }

    def get_product(self, sku: str) -> Product:
        if sku not in self.products:
            raise KeyError(f"Unknown product: {sku}")
        return self.products[sku]

    def check_stock(self, item: CartItem) -> None:
        if item.quantity <= 0:
            raise ValueError("Quantity must be positive")

        product = self.get_product(item.sku)

        # Bug 1: Buying exactly the available stock should be allowed.
        if item.quantity >= product.stock:
            raise InventoryError(
                f"Not enough stock for {product.name}"
            )

    def calculate_subtotal(self, items: List[CartItem]) -> Money:
        subtotal = Money("0.00")

        for item in items:
            self.check_stock(item)
            product = self.get_product(item.sku)
            subtotal += product.price * item.quantity

        return subtotal.quantize(Money("0.01"))

    def calculate_discount(
        self,
        subtotal: Money,
        coupon_code: str | None,
    ) -> Money:
        if coupon_code is None:
            return Money("0.00")

        if coupon_code != "SAVE10":
            raise CouponError("Invalid coupon code")

        # Bug 2: The coupon should work at exactly 300.00.
        if subtotal <= self.COUPON_MINIMUM:
            raise CouponError("Minimum order value not reached")

        return (subtotal * self.COUPON_RATE).quantize(
            Money("0.01")
        )

    def calculate_shipping(self, discounted_subtotal: Money) -> Money:
        if discounted_subtotal >= self.FREE_SHIPPING_THRESHOLD:
            return Money("0.00")

        return self.STANDARD_SHIPPING

    def summarize(
        self,
        items: List[CartItem],
        coupon_code: str | None = None,
    ) -> OrderSummary:
        if not items:
            raise ValueError("Cart cannot be empty")

        subtotal = self.calculate_subtotal(items)
        discount = self.calculate_discount(subtotal, coupon_code)
        discounted_subtotal = subtotal - discount
        shipping = self.calculate_shipping(discounted_subtotal)

        return OrderSummary(
            subtotal=subtotal,
            discount=discount,
            shipping=shipping,
            total=(discounted_subtotal + shipping).quantize(
                Money("0.01")
            ),
            items=list(items),
        )