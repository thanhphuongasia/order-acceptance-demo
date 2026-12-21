"""Order pricing: VAT on an order and the cancellation fee."""
from __future__ import annotations

VAT_PERCENT = 10
CANCEL_FEE_PERCENT = 10
CANCEL_FEE_MIN = 20_000


def order_totals(lines: list[tuple[int, int]]) -> tuple[int, int, int]:
    """Return (subtotal, vat, total) for lines of (unit_price, quantity); amounts in whole VND."""
    subtotal = sum(price * qty for price, qty in lines)
    vat = subtotal * VAT_PERCENT // 100
    return subtotal, vat, subtotal + vat


def cancellation_fee(order_value: int) -> int:
    """Fee for cancelling an order worth `order_value`: a percentage of it, never below the minimum."""
    return max(order_value * CANCEL_FEE_PERCENT // 100, CANCEL_FEE_MIN)
