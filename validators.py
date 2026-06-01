"""
Input validation for trading bot CLI arguments.
"""

from typing import Optional


VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_MARKET"}


class ValidationError(Exception):
    """Raised when user input fails validation."""
    pass


def validate_symbol(symbol: str) -> str:
    """
    Validate and normalise a trading symbol.

    Args:
        symbol: e.g. 'btcusdt' or 'BTCUSDT'

    Returns:
        Upper-cased symbol string

    Raises:
        ValidationError: if symbol is empty or contains spaces
    """
    symbol = symbol.strip().upper()
    if not symbol:
        raise ValidationError("Symbol cannot be empty.")
    if " " in symbol:
        raise ValidationError(f"Invalid symbol '{symbol}': must not contain spaces.")
    return symbol


def validate_side(side: str) -> str:
    """
    Validate order side.

    Args:
        side: 'BUY' or 'SELL' (case-insensitive)

    Returns:
        Upper-cased side string

    Raises:
        ValidationError: if side is not BUY or SELL
    """
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValidationError(
            f"Invalid side '{side}'. Must be one of: {', '.join(VALID_SIDES)}."
        )
    return side


def validate_order_type(order_type: str) -> str:
    """
    Validate order type.

    Args:
        order_type: 'MARKET', 'LIMIT', or 'STOP_MARKET' (case-insensitive)

    Returns:
        Upper-cased order type string

    Raises:
        ValidationError: if order type is not supported
    """
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}'. "
            f"Must be one of: {', '.join(VALID_ORDER_TYPES)}."
        )
    return order_type


def validate_quantity(quantity: float) -> float:
    """
    Validate order quantity.

    Args:
        quantity: numeric quantity value

    Returns:
        Validated quantity as float

    Raises:
        ValidationError: if quantity is zero or negative
    """
    if quantity <= 0:
        raise ValidationError(
            f"Quantity must be a positive number, got {quantity}."
        )
    return float(quantity)


def validate_price(price: Optional[float], order_type: str) -> Optional[float]:
    """
    Validate limit price.

    Args:
        price: numeric price value (None allowed for MARKET orders)
        order_type: the order type string (already validated)

    Returns:
        Validated price as float, or None for MARKET orders

    Raises:
        ValidationError: if price is required but missing, or negative
    """
    if order_type == "MARKET":
        return None  # price is irrelevant for market orders

    if price is None:
        raise ValidationError(
            f"Price is required for {order_type} orders."
        )
    if price <= 0:
        raise ValidationError(
            f"Price must be a positive number, got {price}."
        )
    return float(price)


def validate_stop_price(stop_price: Optional[float], order_type: str) -> Optional[float]:
    """
    Validate stop price for STOP_MARKET orders.

    Args:
        stop_price: numeric stop price (required for STOP_MARKET)
        order_type: the order type string

    Returns:
        Validated stop price as float, or None

    Raises:
        ValidationError: if stop price is required but missing/invalid
    """
    if order_type != "STOP_MARKET":
        return None

    if stop_price is None:
        raise ValidationError("Stop price is required for STOP_MARKET orders.")
    if stop_price <= 0:
        raise ValidationError(
            f"Stop price must be a positive number, got {stop_price}."
        )
    return float(stop_price)
