"""
Order placement logic — sits between the CLI layer and the raw API client.
Formats requests, handles responses, and prints human-readable summaries.
"""

from typing import Optional

from .client import BinanceFuturesClient, BinanceAPIError
from .logging_config import setup_logger

logger = setup_logger("trading_bot.orders")


def _print_divider(char: str = "─", width: int = 60) -> None:
    print(char * width)


def _format_order_summary(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float],
    stop_price: Optional[float],
) -> None:
    """Print a formatted order-request summary to stdout."""
    _print_divider()
    print("  📋  ORDER REQUEST SUMMARY")
    _print_divider()
    print(f"  Symbol     : {symbol}")
    print(f"  Side       : {side}")
    print(f"  Type       : {order_type}")
    print(f"  Quantity   : {quantity}")
    if price is not None:
        print(f"  Price      : {price}")
    if stop_price is not None:
        print(f"  Stop Price : {stop_price}")
    _print_divider()


def _format_order_response(response: dict) -> None:
    """Print key fields from the Binance order response."""
    _print_divider()
    print("  ✅  ORDER RESPONSE")
    _print_divider()
    fields = [
        ("Order ID",      response.get("orderId")),
        ("Client OID",    response.get("clientOrderId")),
        ("Symbol",        response.get("symbol")),
        ("Side",          response.get("side")),
        ("Type",          response.get("type")),
        ("Status",        response.get("status")),
        ("Orig Qty",      response.get("origQty")),
        ("Executed Qty",  response.get("executedQty")),
        ("Avg Price",     response.get("avgPrice")),
        ("Price",         response.get("price")),
        ("Update Time",   response.get("updateTime")),
    ]
    for label, value in fields:
        if value not in (None, "", "0", "0.00000000"):
            print(f"  {label:<14}: {value}")
    _print_divider()


def place_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
    stop_price: Optional[float] = None,
) -> None:
    """
    Place an order via the client and print a clean summary.

    Args:
        client:     Initialised BinanceFuturesClient
        symbol:     Trading pair, e.g. 'BTCUSDT'
        side:       'BUY' or 'SELL'
        order_type: 'MARKET', 'LIMIT', or 'STOP_MARKET'
        quantity:   Order size
        price:      Limit price (LIMIT orders)
        stop_price: Trigger price (STOP_MARKET orders)
    """
    _format_order_summary(symbol, side, order_type, quantity, price, stop_price)

    try:
        response = client.place_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
        )
        _format_order_response(response)
        logger.info(
            "Order placed successfully — orderId=%s status=%s",
            response.get("orderId"),
            response.get("status"),
        )
        print("\n  🎉  Order placed successfully!\n")

    except BinanceAPIError as exc:
        logger.error("API error while placing order: %s", exc)
        print(f"\n  ❌  API Error [{exc.code}]: {exc.message}\n")
        raise SystemExit(1)

    except Exception as exc:
        logger.exception("Unexpected error while placing order: %s", exc)
        print(f"\n  ❌  Unexpected error: {exc}\n")
        raise SystemExit(1)
