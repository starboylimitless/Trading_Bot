"""
Input validators for order parameters.
All validation errors raise ValueError with clear messages.
"""


VALID_SIDES = ("BUY", "SELL")
VALID_ORDER_TYPES = ("MARKET", "LIMIT")


def validate_symbol(symbol: str) -> str:
    """Validate and normalize trading symbol (e.g. BTCUSDT)."""
    if not symbol or not symbol.strip():
        raise ValueError("Symbol is required (e.g. BTCUSDT).")
    cleaned = symbol.strip().upper()
    if not cleaned.isalnum():
        raise ValueError(f"Symbol must be alphanumeric, got: '{symbol}'.")
    return cleaned


def validate_side(side: str) -> str:
    """Validate order side: BUY or SELL."""
    normalized = side.strip().upper()
    if normalized not in VALID_SIDES:
        raise ValueError(f"Side must be one of {VALID_SIDES}, got: '{side}'.")
    return normalized


def validate_order_type(order_type: str) -> str:
    """Validate order type: MARKET or LIMIT."""
    normalized = order_type.strip().upper()
    if normalized not in VALID_ORDER_TYPES:
        raise ValueError(
            f"Order type must be one of {VALID_ORDER_TYPES}, got: '{order_type}'."
        )
    return normalized


def validate_quantity(quantity: float) -> float:
    """Validate quantity is a positive number."""
    if quantity is None or quantity <= 0:
        raise ValueError(f"Quantity must be positive, got: {quantity}.")
    return quantity


def validate_price(price: float | None, order_type: str) -> float | None:
    """
    Validate price based on order type.
    Required for LIMIT; ignored for MARKET.
    """
    if order_type == "LIMIT":
        if price is None or price <= 0:
            raise ValueError(
                f"Price is required and must be positive for {order_type} orders."
            )
        return price
    return None  # MARKET orders don't use price
