"""
Order placement logic.
Validates inputs, builds order params, and delegates to the API client.
"""

import logging
from bot.client import BinanceClient
from bot.validators import (
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
)

logger = logging.getLogger("trading_bot.orders")


def place_market_order(client: BinanceClient, symbol: str, side: str, quantity: float) -> dict:
    """
    Place a MARKET order.

    Args:
        client: Authenticated BinanceClient instance.
        symbol: Trading pair (e.g. BTCUSDT).
        side: BUY or SELL.
        quantity: Order quantity.

    Returns:
        dict: Order response from Binance API.
    """
    symbol = validate_symbol(symbol)
    side = validate_side(side)
    validate_order_type("MARKET")
    quantity = validate_quantity(quantity)

    logger.info("Preparing MARKET %s order: %s qty=%s", side, symbol, quantity)

    return client.place_order(
        symbol=symbol,
        side=side,
        type="MARKET",
        quantity=quantity,
    )


def place_limit_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    time_in_force: str = "GTC",
) -> dict:
    """
    Place a LIMIT order.

    Args:
        client: Authenticated BinanceClient instance.
        symbol: Trading pair (e.g. BTCUSDT).
        side: BUY or SELL.
        quantity: Order quantity.
        price: Limit price.
        time_in_force: Time in force (default: GTC).

    Returns:
        dict: Order response from Binance API.
    """
    symbol = validate_symbol(symbol)
    side = validate_side(side)
    validate_order_type("LIMIT")
    quantity = validate_quantity(quantity)
    price = validate_price(price, "LIMIT")

    logger.info(
        "Preparing LIMIT %s order: %s qty=%s price=%s tif=%s",
        side, symbol, quantity, price, time_in_force,
    )

    return client.place_order(
        symbol=symbol,
        side=side,
        type="LIMIT",
        quantity=quantity,
        price=price,
        timeInForce=time_in_force,
    )
