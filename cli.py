"""
CLI entry point for the trading bot.
Uses Typer for argument parsing and Rich for formatted output.
"""

import sys
import os
import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from bot.client import BinanceClient, BinanceAPIError
from bot.logging_config import setup_logging
from bot.orders import place_market_order, place_limit_order

import httpx

# Fix Windows console encoding for Rich output
if sys.platform == "win32":
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

app = typer.Typer(
    name="trading-bot",
    help="Binance Futures Testnet Trading Bot (USDT-M)",
    add_completion=False,
)
console = Console(force_terminal=True)


def _print_request_summary(
    symbol: str, side: str, order_type: str, quantity: float,
    price: float | None = None,
):
    """Display a formatted order request summary."""
    table = Table(title="Order Request", show_header=False, border_style="cyan")
    table.add_column("Field", style="bold")
    table.add_column("Value")

    table.add_row("Symbol", symbol.upper())
    table.add_row("Side", side.upper())
    table.add_row("Type", order_type.upper())
    table.add_row("Quantity", str(quantity))
    if price is not None:
        table.add_row("Price", str(price))

    console.print(table)
    console.print()


def _print_order_response(response: dict):
    """Display a formatted order response."""
    table = Table(title="Order Response", show_header=False, border_style="green")
    table.add_column("Field", style="bold")
    table.add_column("Value")

    table.add_row("Order ID", str(response.get("orderId", "N/A")))
    table.add_row("Symbol", response.get("symbol", "N/A"))
    table.add_row("Side", response.get("side", "N/A"))
    table.add_row("Type", response.get("type", "N/A"))
    table.add_row("Status", response.get("status", "N/A"))
    table.add_row("Orig Qty", response.get("origQty", "N/A"))
    table.add_row("Executed Qty", response.get("executedQty", "N/A"))
    table.add_row("Avg Price", response.get("avgPrice", "N/A"))
    price = response.get("price", "0")
    if price and price not in ("0", "0.00"):
        table.add_row("Price", price)
    table.add_row("Time in Force", response.get("timeInForce", "N/A"))

    console.print(table)
    console.print(
        Panel("[bold green]Order placed successfully![/bold green]", expand=False)
    )


@app.command()
def order(
    symbol: str = typer.Option(..., "--symbol", "-s", help="Trading pair (e.g. BTCUSDT)"),
    side: str = typer.Option(..., "--side", "-S", help="Order side: BUY or SELL"),
    order_type: str = typer.Option(
        ..., "--type", "-t", help="Order type: MARKET or LIMIT"
    ),
    quantity: float = typer.Option(..., "--quantity", "-q", help="Order quantity"),
    price: float = typer.Option(None, "--price", "-p", help="Limit price (required for LIMIT orders)"),
):
    """
    Place an order on Binance Futures Testnet (USDT-M).

    Examples:

        Market buy:   python cli.py -s BTCUSDT -S BUY -t MARKET -q 0.001

        Limit sell:   python cli.py -s BTCUSDT -S SELL -t LIMIT -q 0.001 -p 100000
    """
    # Initialize logging
    logger = setup_logging()

    # Print request summary
    _print_request_summary(symbol, side, order_type, quantity, price)

    try:
        # Validate order type early (before client init)
        normalized_type = order_type.strip().upper()
        if normalized_type not in ("MARKET", "LIMIT"):
            console.print(
                f"[bold red]Unknown order type: {order_type}. "
                f"Must be MARKET or LIMIT.[/bold red]"
            )
            raise typer.Exit(code=1)

        # Initialize client (requires API credentials)
        client = BinanceClient()

        # Route to correct order function
        if normalized_type == "MARKET":
            response = place_market_order(client, symbol, side, quantity)

        elif normalized_type == "LIMIT":
            response = place_limit_order(client, symbol, side, quantity, price)

        # Print response
        _print_order_response(response)

    except ValueError as e:
        logger.error("Validation error: %s", e)
        console.print(Panel(f"[bold red]Validation Error:[/bold red] {e}", expand=False))
        raise typer.Exit(code=1)

    except BinanceAPIError as e:
        logger.error("API error: %s", e)
        console.print(Panel(f"[bold red]API Error:[/bold red] {e}", expand=False))
        raise typer.Exit(code=1)

    except httpx.RequestError as e:
        logger.error("Network error: %s", e)
        console.print(
            Panel(f"[bold red]Network Error:[/bold red] Could not reach Binance API.\n{e}", expand=False)
        )
        raise typer.Exit(code=1)

    except Exception as e:
        logger.exception("Unexpected error: %s", e)
        console.print(Panel(f"[bold red]Unexpected Error:[/bold red] {e}", expand=False))
        raise typer.Exit(code=1)

    finally:
        if "client" in locals():
            client.close()


if __name__ == "__main__":
    app()
