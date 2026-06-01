# 🤖 Trading Bot — Binance Futures Testnet (USDT-M)

A clean, production-style Python CLI for placing orders on the Binance Futures Testnet.

---

## Features

- ✅ Market, Limit, and **Stop-Market** orders (bonus)
- ✅ BUY and SELL support
- ✅ Input validation with clear error messages
- ✅ Structured logging (file + console, rotating)
- ✅ Clean separation: `client.py` (API layer) / `orders.py` (logic) / `cli.py` (interface)
- ✅ Credentials via `.env` file or CLI flags
- ✅ No external SDK dependency — uses plain `requests`

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST API wrapper (signing, HTTP)
│   ├── orders.py          # Order placement logic + output formatting
│   ├── validators.py      # Input validation functions
│   └── logging_config.py  # Logger setup (file + console)
├── logs/
│   └── trading_bot.log    # Auto-created on first run
├── cli.py                 # CLI entry point (argparse)
├── .env.example           # Template — copy to .env
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Get Testnet API Credentials

1. Go to [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Log in with your GitHub account
3. Navigate to **API Key** section → generate a key pair
4. Copy your **API Key** and **Secret Key**

### 2. Install Dependencies

```bash
# Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# Install requirements
pip install -r requirements.txt
```

### 3. Configure Credentials

```bash
cp .env.example .env
# Edit .env and paste your API key and secret
```

---

## How to Run

### Place a Market BUY order

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Place a Limit SELL order

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 70000
```

### Place a Stop-Market BUY order (bonus)

```bash
python cli.py --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.001 --stop-price 65000
```

### Pass credentials via flags (instead of .env)

```bash
python cli.py \
  --symbol ETHUSDT \
  --side BUY \
  --type MARKET \
  --quantity 0.01 \
  --api-key YOUR_KEY \
  --api-secret YOUR_SECRET
```

### Show help

```bash
python cli.py --help
```

---

## Sample Output

```
────────────────────────────────────────────────────────────
  📋  ORDER REQUEST SUMMARY
────────────────────────────────────────────────────────────
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Quantity   : 0.001
────────────────────────────────────────────────────────────
────────────────────────────────────────────────────────────
  ✅  ORDER RESPONSE
────────────────────────────────────────────────────────────
  Order ID      : 3927461823
  Symbol        : BTCUSDT
  Side          : BUY
  Type          : MARKET
  Status        : FILLED
  Orig Qty      : 0.001
  Executed Qty  : 0.001
  Avg Price     : 67843.20
────────────────────────────────────────────────────────────

  🎉  Order placed successfully!
```

---

## Logging

All logs are written to `logs/trading_bot.log` (auto-created).

- **DEBUG** level in file — full request params, raw API responses
- **INFO** level on console — key events only
- Rotating file handler: max 5 MB, keeps 3 backups

```
2026-05-30 10:22:01 | INFO     | trading_bot.cli    | CLI args validated — symbol=BTCUSDT side=BUY type=MARKET qty=0.001 price=None stop=None
2026-05-30 10:22:01 | DEBUG    | trading_bot.client | POST https://testnet.binancefuture.com/fapi/v1/order  params={...}
2026-05-30 10:22:02 | INFO     | trading_bot.orders | Order placed successfully — orderId=3927461823 status=FILLED
```

---

## Assumptions

1. **Testnet only** — base URL is hardcoded to `https://testnet.binancefuture.com`. Change `TESTNET_BASE_URL` in `client.py` for production (at your own risk).
2. **LIMIT orders** use `timeInForce=GTC` by default.
3. **Quantity precision** — Binance enforces symbol-specific lot-size rules. Use values valid for your symbol (e.g. `0.001` BTC minimum on testnet).
4. **No position management** — this bot places orders only; it does not track open positions or P&L.

---

## Requirements

- Python 3.8+
- `requests` >= 2.31.0
- `python-dotenv` >= 1.0.0
