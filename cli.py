import re
import click
from client import FuturesClient
from binance.exceptions import BinanceAPIException
from requests.exceptions import RequestException


def validate_symbol(ctx, param, value):
    if not re.match(r"^[A-Z0-9]{2,20}$", value):
        raise click.BadParameter(
            f"Invalid symbol '{value}'. Must be 2-20 uppercase alphanumeric chars (e.g. BTCUSDT)."
        )
    return value


@click.group()
def cli():
    """Binance Futures Testnet Trading Bot"""
    pass


@cli.command()
@click.option(
    "--symbol",
    required=True,
    callback=validate_symbol,
    help="Trading pair, e.g. BTCUSDT",
)
@click.option(
    "--side",
    required=True,
    type=click.Choice(["BUY", "SELL"], case_sensitive=True),
    help="Order side",
)
@click.option(
    "--type",
    "order_type",
    required=True,
    type=click.Choice(["MARKET", "LIMIT"], case_sensitive=True),
    help="Order type",
)
@click.option(
    "--quantity",
    required=True,
    type=float,
    help="Order quantity",
)
@click.option(
    "--price",
    type=float,
    default=None,
    help="Limit price (required for LIMIT orders)",
)
def order(symbol, side, order_type, quantity, price):
    if quantity <= 0:
        raise click.BadParameter("Quantity must be greater than 0.")

    if order_type == "LIMIT" and price is None:
        raise click.BadParameter("--price is required for LIMIT orders.")

    if order_type == "LIMIT" and price <= 0:
        raise click.BadParameter("Price must be greater than 0.")

    click.echo()
    click.echo("=" * 50)
    click.echo("  ORDER SUMMARY")
    click.echo("=" * 50)
    click.echo(f"  Symbol:   {symbol}")
    click.echo(f"  Side:     {side}")
    click.echo(f"  Type:     {order_type}")
    click.echo(f"  Quantity: {quantity}")
    if order_type == "LIMIT":
        click.echo(f"  Price:    {price}")
    click.echo("=" * 50)
    click.echo()

    try:
        client = FuturesClient()
    except ValueError as e:
        click.echo(f"Initialization failed: {e}", err=True)
        raise click.Abort()

    try:
        if order_type == "MARKET":
            order = client.place_market_order(symbol, side, quantity)
        else:
            order = client.place_limit_order(symbol, side, quantity, price)

        click.echo()
        click.echo("  Order placed successfully!")
        click.echo("-" * 50)
        click.echo(f"  Order ID:     {order.get('orderId', 'N/A')}")
        click.echo(f"  Status:       {order.get('status', 'N/A')}")
        click.echo(f"  Executed Qty: {order.get('executedQty', 'N/A')}")
        click.echo(f"  Type:         {order.get('type', 'N/A')}")
        click.echo(f"  Side:         {order.get('side', 'N/A')}")
        if order.get("avgPrice") and order["avgPrice"] != "0.00":
            click.echo(f"  Avg Price:    {order['avgPrice']}")
        click.echo("-" * 50)
        click.echo()

    except BinanceAPIException as e:
        click.echo()
        click.echo(f"  Order failed: API error {e.code} - {e.message}")
        click.echo()
        raise click.Abort()

    except RequestException as e:
        click.echo()
        click.echo(f"  Order failed: Network error - {e}")
        click.echo()
        raise click.Abort()

    except Exception as e:
        click.echo()
        click.echo(f"  Order failed: {e}")
        click.echo()
        raise click.Abort()


@cli.command()
def balance():
    """Show futures account balance"""
    try:
        client = FuturesClient()
    except ValueError as e:
        click.echo(f"Initialization failed: {e}", err=True)
        raise click.Abort()

    try:
        balances = client.get_account_balance()
        click.echo()
        click.echo("=" * 50)
        click.echo("  FUTURES ACCOUNT BALANCE")
        click.echo("=" * 50)
        click.echo(f"  {'Asset':<10} {'Balance':<20} {'Available':<20}")
        click.echo("-" * 50)
        for b in balances:
            asset = b.get("asset", "")
            balance_val = b.get("balance", "0")
            available = b.get("availableBalance", "0")
            if float(balance_val) > 0 or float(available) > 0:
                click.echo(f"  {asset:<10} {balance_val:<20} {available:<20}")
        click.echo("=" * 50)
        click.echo()

    except BinanceAPIException as e:
        click.echo()
        click.echo(f"  Failed: API error {e.code} - {e.message}")
        click.echo()
        raise click.Abort()

    except RequestException as e:
        click.echo()
        click.echo(f"  Failed: Network error - {e}")
        click.echo()
        raise click.Abort()

    except Exception as e:
        click.echo()
        click.echo(f"  Failed: {e}")
        click.echo()
        raise click.Abort()


if __name__ == "__main__":
    cli()
