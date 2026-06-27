"""Order placement logic — sits between the CLI and the raw API client."""

from typing import Optional

from .client import BinanceClient, BinanceAPIError
from .logging_config import setup_logging
from .validators import validate_order_params, ValidationError

logger = setup_logging()


def _build_order_payload(params: dict) -> dict:
    """Convert validated params dict to the Binance API payload."""
    payload = {
        "symbol": params["symbol"],
        "side": params["side"],
        "type": params["order_type"],
        "quantity": params["quantity"],
    }

    if params["order_type"] == "LIMIT":
        payload["price"] = params["price"]
        payload["timeInForce"] = "GTC"  # Good-Till-Cancel

    if params["order_type"] == "STOP_MARKET":
        payload["stopPrice"] = params["stop_price"]

    return payload


def place_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str] = None,
    stop_price: Optional[str] = None,
) -> dict:
    """
    Validate inputs, build the payload, call the API, and return a
    normalised result dict with keys: success, order_id, status,
    executed_qty, avg_price, raw.
    """
    # 1. Validate
    try:
        params = validate_order_params(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
        )
    except ValidationError as exc:
        logger.error("Validation failed: %s", exc)
        raise

    # 2. Build payload
    payload = _build_order_payload(params)

    # 3. Log request summary
    logger.info(
        "ORDER REQUEST | symbol=%s side=%s type=%s qty=%s price=%s stopPrice=%s",
        params["symbol"],
        params["side"],
        params["order_type"],
        params["quantity"],
        params.get("price", "N/A"),
        params.get("stop_price", "N/A"),
    )

    # 4. Send to API
    try:
        raw = client.place_order(**payload)
    except BinanceAPIError as exc:
        logger.error("API error placing order: %s", exc)
        raise
    except Exception as exc:
        logger.error("Unexpected error placing order: %s", exc)
        raise

    # 5. Normalise response
    result = {
        "success": True,
        "order_id": raw.get("orderId"),
        "client_order_id": raw.get("clientOrderId"),
        "symbol": raw.get("symbol"),
        "side": raw.get("side"),
        "type": raw.get("type"),
        "status": raw.get("status"),
        "executed_qty": raw.get("executedQty", "0"),
        "avg_price": raw.get("avgPrice", "0"),
        "orig_qty": raw.get("origQty"),
        "price": raw.get("price", "N/A"),
        "raw": raw,
    }

    logger.info(
        "ORDER SUCCESS | orderId=%s status=%s executedQty=%s avgPrice=%s",
        result["order_id"],
        result["status"],
        result["executed_qty"],
        result["avg_price"],
    )

    return result
