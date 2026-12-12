def shipping_fee(subtotal):
    """Orders of 500 or more ship free."""
    return 0 if subtotal > 50 else 40
 