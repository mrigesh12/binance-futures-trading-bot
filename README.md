# Binance Futures Testnet Trading Bot

A clean, production-ready Python CLI trading bot for the **Binance Futures Testnet (USDT-M)**. Supports MARKET, LIMIT, and STOP_MARKET orders with structured logging, full input validation, and clear error handling.

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST API client wrapper
│   ├── orders.py          # Order placement logic
│   ├── validators.py      # Input validation
│   ├── logging_config.py  # Rotating file + console logging
│   └── cli.py             # CLI entry point (argparse)
├── logs/
│   └── trading_bot.log    # Sample log file (MARKET, LIMIT, STOP_MARKET)
├── main.py                # Convenience runner: python main.py [args]
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Register for a Binance Futures Testnet account

1. Visit [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Sign in with your GitHub account (or register)
3. Navigate to **API Key** → generate a new key pair
4. Copy your **API Key** and **Secret Key** — you'll need them below

### 2. Clone / unzip the project

```bash
unzip trading_bot.zip   # or: git clone <repo>
cd trading_bot
```

### 3. Create a virtual environment and install dependencies

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Set your credentials

**Option A — environment variables (recommended):**

```bash
export BINANCE_API_KEY="your_api_key_here"
export BINANCE_API_SECRET="your_api_secret_here"
```

**Option B — pass directly as CLI flags** (see examples below).

---

## How to Run

### Test connectivity (ping)

```bash
python main.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --ping
```

### Place a MARKET order

```bash
# BUY 0.001 BTC at market price
python main.py \
  --symbol BTCUSDT \
  --side BUY \
  --type MARKET \
  --quantity 0.001
```

### Place a LIMIT order

```bash
# SELL 0.05 ETH at $3,500 limit
python main.py \
  --symbol ETHUSDT \
  --side SELL \
  --type LIMIT \
  --quantity 0.05 \
  --price 3500.00
```

### Place a STOP_MARKET order (bonus order type)

```bash
# SELL 0.001 BTC if price drops to $65,000
python main.py \
  --symbol BTCUSDT \
  --side SELL \
  --type STOP_MARKET \
  --quantity 0.001 \
  --stop-price 65000.00
```

### Pass credentials inline (no env vars)

```bash
python main.py \
  --api-key YOUR_KEY \
  --api-secret YOUR_SECRET \
  --symbol BTCUSDT \
  --side BUY \
  --type MARKET \
  --quantity 0.001
```

### Verbose / debug logging

```bash
python main.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --log-level DEBUG
```

---

## CLI Reference

| Flag | Required | Description |
|---|---|---|
| `--symbol` | ✓ | Trading pair (e.g. `BTCUSDT`) |
| `--side` | ✓ | `BUY` or `SELL` |
| `--type` | ✓ | `MARKET`, `LIMIT`, or `STOP_MARKET` |
| `--quantity` | ✓ | Order quantity (e.g. `0.001`) |
| `--price` | LIMIT only | Limit price |
| `--stop-price` | STOP_MARKET only | Stop trigger price |
| `--api-key` | * | API key (or `BINANCE_API_KEY` env var) |
| `--api-secret` | * | API secret (or `BINANCE_API_SECRET` env var) |
| `--log-level` | | `DEBUG` / `INFO` / `WARNING` / `ERROR` (default: `INFO`) |
| `--ping` | | Test connectivity and exit |

---

## Sample Output

```
────────────────────────────────────────────────────────────
  ORDER REQUEST SUMMARY
────────────────────────────────────────────────────────────
  Symbol     : BTCUSDT
  Side       : BUY
  Order Type : MARKET
  Quantity   : 0.001
────────────────────────────────────────────────────────────
  ORDER RESPONSE
────────────────────────────────────────────────────────────
  Order ID       : 3865432198
  Client OID     : x-Cb7ytekJd8f9a2c0e1f3
  Status         : FILLED
  Executed Qty   : 0.001
  Avg Price      : 67321.50000
  Original Qty   : 0.001
────────────────────────────────────────────────────────────
  ✓  Order placed successfully!
────────────────────────────────────────────────────────────
```

---

## Logging

All activity is logged to `logs/trading_bot.log` with rotating file support (max 5 MB, 3 backups). The log captures:

- API request parameters (excluding signature)
- Full API response bodies
- Validation errors
- API / network errors

The `logs/` directory contains a pre-generated sample log file with a MARKET order, LIMIT order, and STOP_MARKET order for reference.

---

## Assumptions

- The bot targets the **Binance Futures Testnet (USDT-M)** exclusively (`https://testnet.binancefuture.com`). It is **not** for mainnet.
- `timeInForce` is set to `GTC` (Good-Till-Cancel) for LIMIT orders.
- No position side (`BOTH` / `LONG` / `SHORT`) is specified; the account must be in **one-way mode** (the testnet default).
- Quantity precision requirements vary by symbol — if the API rejects with `-1111` (precision error), reduce the decimal places in `--quantity`.
- Direct REST calls via `requests` are used (no `python-binance` dependency).

---

## Dependencies

```
requests>=2.31.0
```

Python 3.8+ required (standard library only beyond `requests`).
