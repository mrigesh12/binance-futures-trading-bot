"""CLI entry point for the Binance Futures Testnet Trading Bot."""

import argparse
import os
import sys

from .client import BinanceClient, BinanceAPIError
from .logging_config import setup_logging
from .orders import place_order
from .validators import ValidationError

logger = setup_logging()

# ── ANSI colours (disabled on Windows if not supported) ──────────────────────
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
BOLD = "\033[1m"
RESET = "\033[0m"


def _color(text: str, code: str) -> str:
    if sys.stdout.isatty():
        return f"{code}{text}{RESET}"
    return text


def _print_separator():
    print(_color("─" * 60, CYAN))


def _print_order_summary(args):
    _print_separator()
    print(_color("  ORDER REQUEST SUMMARY", BOLD))
    _print_separator()
    print(f"  Symbol     : {_color(args.symbol.upper(), YELLOW)}")
    print(f"  Side       : {_color(args.side.upper(), YELLOW)}")
    print(f"  Order Type : {_color(args.type.upper(), YELLOW)}")
    print(f"  Quantity   : {_color(str(args.quantity), YELLOW)}")
    if args.price:
        print(f"  Price      : {_color(str(args.price), YELLOW)}")
    if args.stop_price:
        print(f"  Stop Price : {_color(str(args.stop_price), YELLOW)}")
    _print_separator()


def _print_order_result(result: dict):
    print(_color("  ORDER RESPONSE", BOLD))
    _print_separator()
    print(f"  Order ID       : {_color(str(result['order_id']), GREEN)}")
    print(f"  Client OID     : {result.get('client_order_id', 'N/A')}")
    print(f"  Status         : {_color(result['status'], GREEN)}")
    print(f"  Executed Qty   : {result['executed_qty']}")
    print(f"  Avg Price      : {result['avg_price']}")
    print(f"  Original Qty   : {result.get('orig_qty', 'N/A')}")
    _print_separator()
    print(_color("  ✓  Order placed successfully!", GREEN + BOLD))
    _print_separator()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Binance Futures Testnet Trading Bot — place MARKET, LIMIT, or STOP_MARKET orders.",
        formatter_class=argparse.RawTextHelpFormatter,
    )

    # Credentials (env vars as fallback)
    parser.add_argument(
        "--api-key",
        default=os.environ.get("BINANCE_API_KEY", ""),
        help="Binance Futures Testnet API key\n(or set BINANCE_API_KEY env var)",
    )
    parser.add_argument(
        "--api-secret",
        default=os.environ.get("BINANCE_API_SECRET", ""),
        help="Binance Futures Testnet API secret\n(or set BINANCE_API_SECRET env var)",
    )

    # Order parameters
    parser.add_argument(
        "--symbol",
        required=True,
        help="Trading pair symbol, e.g. BTCUSDT",
    )
    parser.add_argument(
        "--side",
        required=True,
        choices=["BUY", "SELL"],
        type=str.upper,
        help="Order side: BUY or SELL",
    )
    parser.add_argument(
        "--type",
        required=True,
        choices=["MARKET", "LIMIT", "STOP_MARKET"],
        type=str.upper,
        dest="type",
        help="Order type: MARKET, LIMIT, or STOP_MARKET",
    )
    parser.add_argument(
        "--quantity",
        required=True,
        type=str,
        help="Order quantity (e.g. 0.001)",
    )
    parser.add_argument(
        "--price",
        default=None,
        type=str,
        help="Limit price — required for LIMIT orders",
    )
    parser.add_argument(
        "--stop-price",
        dest="stop_price",
        default=None,
        type=str,
        help="Stop price — required for STOP_MARKET orders",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging verbosity (default: INFO)",
    )
    parser.add_argument(
        "--ping",
        action="store_true",
        help="Ping the API and exit (useful to verify credentials & connectivity)",
    )

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    # Re-init logger with requested level
    setup_logging(args.log_level)
    logger.debug("CLI args: %s", vars(args))

    # Credentials check
    if not args.api_key or not args.api_secret:
        parser.error(
            "API key and secret are required.\n"
            "Pass --api-key / --api-secret or set BINANCE_API_KEY / BINANCE_API_SECRET."
        )

    client = BinanceClient(api_key=args.api_key, api_secret=args.api_secret)

    # --ping mode
    if args.ping:
        ok = client.ping()
        if ok:
            print(_color("✓  API ping successful!", GREEN))
        else:
            print(_color("✗  API ping failed. Check your connection.", RED))
            sys.exit(1)
        return

    # Print what we are about to do
    _print_order_summary(args)

    try:
        result = place_order(
            client=client,
            symbol=args.symbol,
            side=args.side,
            order_type=args.type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )
        _print_order_result(result)

    except ValidationError as exc:
        logger.error("Validation error: %s", exc)
        print(_color(f"\n  ✗  Validation error: {exc}", RED))
        sys.exit(2)

    except BinanceAPIError as exc:
        logger.error("Binance API error [%s]: %s", exc.code, exc.message)
        print(_color(f"\n  ✗  Binance API error [{exc.code}]: {exc.message}", RED))
        sys.exit(3)

    except Exception as exc:
        logger.exception("Unexpected error: %s", exc)
        print(_color(f"\n  ✗  Unexpected error: {exc}", RED))
        sys.exit(4)


if __name__ == "__main__":
    main()
