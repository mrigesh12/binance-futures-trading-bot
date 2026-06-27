"""Input validation for order parameters."""

from decimal import Decimal, InvalidOperation

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_MARKET"}


class ValidationError(ValueError):
    """Raised when order input validation fails."""
    pass


def validate_symbol(symbol: str) -> str:
    symbol = symbol.strip().upper()
    if not symbol or not symbol.isalnum():
        raise ValidationError(
            f"Invalid symbol '{symbol}'. Must be alphanumeric (e.g. BTCUSDT)."
        )
    return symbol


def validate_side(side: str) -> str:
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValidationError(
            f"Invalid side '{side}'. Must be one of: {', '.join(VALID_SIDES)}."
        )
    return side


def validate_order_type(order_type: str) -> str:
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}'. Must be one of: {', '.join(VALID_ORDER_TYPES)}."
        )
    return order_type


def validate_quantity(quantity: str) -> str:
    try:
        qty = Decimal(str(quantity))
        if qty <= 0:
            raise ValidationError("Quantity must be greater than 0.")
    except InvalidOperation:
        raise ValidationError(f"Invalid quantity '{quantity}'. Must be a positive number.")
    return str(qty)


def validate_price(price: str) -> str:
    try:
        p = Decimal(str(price))
        if p <= 0:
            raise ValidationError("Price must be greater than 0.")
    except InvalidOperation:
        raise ValidationError(f"Invalid price '{price}'. Must be a positive number.")
    return str(p)


def validate_stop_price(stop_price: str) -> str:
    return validate_price(stop_price)


def validate_order_params(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str = None,
    stop_price: str = None,
) -> dict:
    """Validate and return cleaned order parameters."""
    params = {
        "symbol": validate_symbol(symbol),
        "side": validate_side(side),
        "order_type": validate_order_type(order_type),
        "quantity": validate_quantity(quantity),
    }

    if params["order_type"] == "LIMIT":
        if not price:
            raise ValidationError("Price is required for LIMIT orders.")
        params["price"] = validate_price(price)

    if params["order_type"] == "STOP_MARKET":
        if not stop_price:
            raise ValidationError("Stop price is required for STOP_MARKET orders.")
        params["stop_price"] = validate_stop_price(stop_price)

    return params
