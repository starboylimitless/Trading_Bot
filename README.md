# Binance Futures Testnet Trading Bot

A Python CLI application for placing orders on Binance Futures Testnet (USDT-M). Supports Market and Limit orders with structured logging, input validation, and enhanced CLI UX.

## Features

- **Market orders** — instant execution at current market price
- **Limit orders** — execution at a specified price or better
- **Enhanced CLI UX** (bonus) — Rich formatted tables, color-coded panels, clear validation messages
- **Structured logging** — all API requests, responses, and errors logged to file
- **Input validation** — clear error messages for invalid parameters

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py          # Package init
│   ├── client.py            # Binance REST API client (HMAC-SHA256 signing)
│   ├── orders.py            # Order placement logic
│   ├── validators.py        # Input validation
│   └── logging_config.py    # Logging setup (file + console)
├── logs/                    # Log files (auto-created)
│   └── trading_bot.log
├── cli.py                   # CLI entry point (Typer + Rich)
├── .env.example             # API credentials template
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup

### Prerequisites

- Python 3.10+
- A [Binance Futures Testnet](https://testnet.binancefuture.com/) account with API credentials

### Installation

```bash
# 1. Clone the repository
git clone <repo-url>
cd trading_bot

# 2. Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate      # Linux/Mac
venv\Scripts\activate         # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure API credentials
cp .env.example .env
# Edit .env with your Binance Testnet API key and secret
```

### API Credentials

1. Go to [https://testnet.binancefuture.com/](https://testnet.binancefuture.com/)
2. Register for a Testnet account with your email and log in
3. Navigate to the API Key section
4. Generate a new API key and secret
5. Copy them into your `.env` file:

```
BINANCE_TESTNET_API_KEY=your_key_here
BINANCE_TESTNET_API_SECRET=your_secret_here
```

## Usage

### Market Order

```bash
# Buy 0.001 BTC at market price
python cli.py -s BTCUSDT -S BUY -t MARKET -q 0.001

# Sell 0.01 ETH at market price
python cli.py -s ETHUSDT -S SELL -t MARKET -q 0.01
```

### Limit Order

```bash
# Buy 0.001 BTC at limit price of $90,000
python cli.py -s BTCUSDT -S BUY -t LIMIT -q 0.001 -p 90000

# Sell 0.01 ETH at limit price of $4,000
python cli.py -s ETHUSDT -S SELL -t LIMIT -q 0.01 -p 4000
```

### CLI Options

| Option | Short | Required | Description |
|--------|-------|----------|-------------|
| `--symbol` | `-s` | Yes | Trading pair (e.g. BTCUSDT) |
| `--side` | `-S` | Yes | BUY or SELL |
| `--type` | `-t` | Yes | MARKET or LIMIT |
| `--quantity` | `-q` | Yes | Order quantity |
| `--price` | `-p` | For LIMIT | Limit price |

### Help

```bash
python cli.py --help
```

## Sample Output

### Successful Market Order

```
    Order Request
┌──────────┬─────────┐
│ Symbol   │ BTCUSDT │
│ Side     │ BUY     │
│ Type     │ MARKET  │
│ Quantity │ 0.001   │
└──────────┴─────────┘

        Order Response
┌───────────────┬─────────────┐
│ Order ID      │ 13060681106 │
│ Symbol        │ BTCUSDT     │
│ Side          │ BUY         │
│ Type          │ MARKET      │
│ Status        │ NEW         │
│ Orig Qty      │ 0.0010      │
│ Executed Qty  │ 0.0000      │
│ Avg Price     │ 0.00        │
│ Time in Force │ GTC         │
└───────────────┴─────────────┘
┌────────────────────────────┐
│ Order placed successfully! │
└────────────────────────────┘
```

### Validation Error

```
┌──────────────────────────────────────────────────────┐
│ Validation Error: Quantity must be positive, got: -5 │
└──────────────────────────────────────────────────────┘
```

## Logging

All API interactions are logged to `logs/trading_bot.log`:

```
2026-04-22 13:50:47 | trading_bot.orders | INFO     | Preparing MARKET BUY order: BTCUSDT qty=0.001
2026-04-22 13:50:47 | trading_bot.client | INFO     | Placing order: {'symbol': 'BTCUSDT', 'side': 'BUY', 'type': 'MARKET', 'quantity': 0.001}
2026-04-22 13:50:48 | trading_bot.client | INFO     | Order placed successfully. Order ID: 13060681106
2026-04-22 13:50:56 | trading_bot.orders | INFO     | Preparing LIMIT SELL order: ETHUSDT qty=0.01 price=4000.0 tif=GTC
2026-04-22 13:50:56 | trading_bot.client | INFO     | Placing order: {'symbol': 'ETHUSDT', 'side': 'SELL', 'type': 'LIMIT', 'quantity': 0.01, 'price': 4000.0, 'timeInForce': 'GTC'}
2026-04-22 13:50:57 | trading_bot.client | INFO     | Order placed successfully. Order ID: 8658871094
```

### What is Logged and Why

| Level | What | Why |
|-------|------|-----|
| **DEBUG** | Server time offset, full API response body | Debugging — only written to file, not shown in console |
| **INFO** | Order preparation, request params, order success with ID | Audit trail — shows what was sent and what came back |
| **ERROR** | Validation errors, API errors (code + message), network failures | Troubleshooting — quickly identify what went wrong |

The logging is intentionally **not noisy**: INFO shows the key events, DEBUG captures raw data for investigation, and ERROR only fires on actual failures.

---

## Technical Details

### How HMAC-SHA256 Signing Works

Binance requires every authenticated request to be signed. The process (in `bot/client.py`):

1. **Add timestamp** — current time in milliseconds (synced with server)
2. **Build query string** — `urlencode()` all params into `key=value&key=value` format
3. **Generate signature** — `HMAC-SHA256(query_string, api_secret)` using Python's `hmac.new()`
4. **Append signature** — add the hex digest as the `signature` param

```python
params["timestamp"] = int(time.time() * 1000) + self._time_offset
query_string = urlencode(params)
signature = hmac.new(
    self.api_secret.encode("utf-8"),
    query_string.encode("utf-8"),
    hashlib.sha256,
).hexdigest()
```

The API key is sent in the `X-MBX-APIKEY` HTTP header (not in the query string).

### Why Timestamp Sync Was Needed

**Problem**: Binance rejects requests where the timestamp differs too much from server time (`-1021: Timestamp outside of recvWindow`). This happens when the local machine clock is out of sync.

**Fix**: On client init, we call `GET /fapi/v1/time` to get the Binance server time, calculate the offset between local and server clocks, and apply that offset to every signed request. This is a standard pattern used by all production Binance clients.

```python
def _calc_time_offset(self) -> int:
    resp = self._http.get("/fapi/v1/time")
    server_time = resp.json()["serverTime"]
    local_time = int(time.time() * 1000)
    return server_time - local_time  # offset in ms
```

### MARKET vs LIMIT Orders

| | MARKET | LIMIT |
|---|--------|-------|
| **Execution** | Immediately at best available price | Only at specified price or better |
| **Required params** | `symbol`, `side`, `quantity` | `symbol`, `side`, `quantity`, `price`, `timeInForce` |
| **Price control** | None — you accept whatever the market offers | Full — you set the exact price |
| **Use case** | Need to enter/exit a position immediately | Want to buy cheaper or sell higher than current price |
| **Risk** | Slippage in volatile markets | Order may never fill if price doesn't reach your level |

---

## Design Decisions & Assumptions

1. **Direct REST calls (httpx)** instead of `python-binance` — demonstrates understanding of API authentication (HMAC-SHA256 signing), request construction, and error handling at the HTTP level.

2. **Testnet base URL**: `https://testnet.binancefuture.com` as specified in the task requirements.

3. **Time in Force**: Defaults to `GTC` (Good Till Cancel) for Limit orders.

4. **No position/leverage management**: This bot is focused on order placement. Leverage and position mode should be configured on the Binance Testnet dashboard.

5. **Credentials via environment**: API keys are loaded from a `.env` file using `python-dotenv`. Never hardcoded.

6. **Enhanced CLI UX (Bonus)**: Uses Typer for argument parsing and Rich for formatted terminal output — tables for request/response data, color-coded panels for success/error states.

## Dependencies

| Package | Purpose |
|---------|---------|
| `httpx` | HTTP client for REST API calls |
| `python-dotenv` | Load API credentials from `.env` |
| `typer` | CLI argument parsing |
| `rich` | Formatted terminal output (tables, panels) |

## Note:
 The Binance Futures Testnet endpoint (https://testnet.binancefuture.com) was used as specified in the assignment. Timestamp synchronization was implemented to handle server time drift.