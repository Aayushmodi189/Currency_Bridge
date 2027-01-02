# Currency Bridge

A Python API wrapper for [ExchangeRate.host](https://exchangerate.host/) that simplifies currency exchange operations through clean methods, API authentication, error handling, retry logic, and in-memory caching.

## Overview

Currency Bridge provides a simple Python interface for interacting with the ExchangeRate.host API. Instead of handling raw API responses and HTTP requests yourself, you can use a dedicated client class to retrieve exchange rates, convert currencies, and fetch supported currency codes.

## Features

- **API Integration:** Connects to ExchangeRate.host API.
- **Currency Rates:** Retrieve the latest exchange rates for selected currencies.
- **Currency Conversion:** Convert an amount from one currency to another.
- **Supported Currencies:** Retrieve the list of available currency codes.
- **API Authentication:** Uses an API key stored in environment variables.
- **Error Handling:** Custom `ApiClientError` exception for readable error messages.
- **Retry Logic:** Automatically retries requests after timeouts, connection errors, rate limits, and server errors.
- **In-Memory Caching:** Stores successful API responses to reduce unnecessary API calls.
- **Cache Expiration:** Cached responses expire after 5 minutes.
- **CLI Interface:** Interact with the wrapper through a command-line interface.
- **Config-Driven Dashboard:** A Streamlit dashboard whose tracked currencies, display preferences, and alert thresholds come from `dashboard/config.json` — edit the config, no code changes needed.
- **Live Refresh:** A manual **Refresh data** button re-fetches rates, with a clearly visible **Last updated** timestamp.
- **Currency Converter:** Convert any supported amount/currency pair from the dashboard.
- **Per-Item Error Handling:** One invalid currency shows an inline error while the rest of the dashboard keeps working.
- **Alert Thresholds:** Optional per-currency thresholds highlight rows whose rate crosses them.

## Project Structure

```text
Currency_Bridge/
│
├── currency_client/
│   ├── __init__.py
│   ├── client.py
│   └── exceptions.py
│
├── dashboard/
│   ├── app.py              # Streamlit dashboard
│   ├── config_loader.py    # load_config() with validation
│   └── config.json         # Tracked items, preferences, alert thresholds
│
├── examples/
│   └── main.py
│
├── tests/
│   └── test_client.py
│
├── .env
├── .gitignore
├── requirements.txt
├── README.md
└── test_api.py
```

## Requirements

- Python 3.10 or later
- ExchangeRate.host API key
- Internet connection

## Installation

Clone the repository:

```bash
git clone https://github.com/Aayushmodi189/Currency_Bridge.git
```

Navigate into the project directory:

```bash
cd Currency_Bridge
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate the virtual environment on Windows:

```powershell
venv\Scripts\activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

## API Configuration

Get an API key from [ExchangeRate.host](https://exchangerate.host/).

Create a `.env` file in the project's root directory:

```env
EXCHANGE_RATE_API_KEY=your_api_key_here
```

Replace `your_api_key_here` with your actual API key.

**Important:** Never upload your `.env` file or expose your API key publicly. The `.gitignore` file excludes it from Git tracking.

## Usage

Run the command-line interface from the project root:

```bash
python -m examples.main
```

The CLI retrieves supported currencies, accepts an amount and currency codes, and displays the conversion result.

### Running the Dashboard

Start the Streamlit dashboard from the project root:

```bash
streamlit run dashboard/app.py
```

The dashboard reads `dashboard/config.json`, fetches live rates for the configured tracked currencies, shows them in a table, and includes a currency converter. Use the **Refresh data** button to re-fetch from the live API; the **Last updated** timestamp shows when data was last refreshed. Editing `dashboard/config.json` (adding/removing tracked items or changing thresholds) updates the dashboard automatically — no code changes needed.

### Using the Client Directly

You can also use `CurrencyClient` in your own Python scripts:

```python
from currency_client import CurrencyClient
from dotenv import load_dotenv
import os

load_dotenv()

api_key = os.getenv("EXCHANGE_RATE_API_KEY")

client = CurrencyClient(api_key)

# Get the latest exchange rate
rates = client.get_latest_rates("USD", "INR")
print(rates)

# Convert currency
result = client.convert(100, "USD", "INR")
print(result)

# Get supported currencies
currencies = client.get_supported_currencies()
print(currencies)
```

## Available Methods

| Method | Description |
|---|---|
| `get_latest_rates(base, symbols)` | Retrieves exchange rates for selected currencies. |
| `convert(amount, base, symbols)` | Converts an amount from one currency to another. |
| `get_supported_currencies()` | Returns supported currency codes. |

## Dashboard Configuration

The dashboard is driven by `dashboard/config.json`. Example:

```json
{
    "client_name": "FxDesk",
    "dashboard_title": "Currency Monitoring Dashboard",
    "base_currency": "USD",
    "tracked_currencies": [
        "INR",
        "EUR",
        "GBP",
        "JPY",
        "AUD"
    ],
    "alert_thresholds": {
        "INR": 90.0,
        "EUR": 0.96,
        "JPY": 165.0
    },
    "refresh_interval": 300,
    "decimal_places": 4,
    "show_last_updated": true
}
```

| Field | Required | Description |
|---|---|---|
| `client_name` | Yes | Client name shown in the dashboard header. |
| `dashboard_title` | Yes | Main dashboard heading. |
| `base_currency` | Yes | Base currency for all tracked rates (e.g. `USD`). |
| `tracked_currencies` | Yes | List of currency codes to monitor. Add or remove entries to change the dashboard — no code changes needed. |
| `refresh_interval` | Yes | Configured refresh interval in seconds. |
| `decimal_places` | Yes | Number of decimal places used when displaying rates and conversions. |
| `show_last_updated` | Yes | Whether to display the last-updated timestamp. |
| `alert_thresholds` | No | Optional map of currency code → numeric threshold. A tracked row is highlighted when its rate is **above** the threshold (e.g. `"INR": 90.0`). Currencies without an entry get no alert. |

`load_config(path)` validates that all required keys are present and raises a clear `ValueError` naming the missing key. If a single tracked currency is invalid, that row shows an inline error while the rest of the dashboard still renders normally.

## Caching

Currency Bridge implements an in-memory response cache inside the API client.

- Successful API responses are stored in a Python dictionary.
- Identical requests reuse previously stored responses.
- Each cached response has a **5-minute expiration time (300 seconds)**.
- Expired entries are removed when they are accessed.
- Different endpoints and request parameters have separate cache entries.

Caching reduces unnecessary API requests when the same data is requested repeatedly.

**Note:** The cache is maintained per `CurrencyClient` instance. It is not persistent and is cleared when the client instance or application ends.

## Error Handling and Retries

Currency Bridge uses a custom exception called `ApiClientError` to handle API-related problems.

It handles:

- Missing API keys.
- Invalid currency inputs.
- Invalid conversion amounts.
- API errors.
- HTTP errors.
- Invalid JSON responses.
- Connection errors.
- Request timeouts.
- API rate limits and server errors.

The client automatically retries eligible failed requests up to **2 additional times** before raising an error.

## Dependencies

- `requests` for HTTP requests.
- `python-dotenv` for environment variable management.
- `streamlit` for the config-driven dashboard UI.
- `certifi`, `charset-normalizer`, `idna`, and `urllib3` as HTTP-related dependencies.

## Learning Objectives

This project was built to practise:

- Working with third-party APIs.
- Reading and handling JSON responses.
- Building reusable Python client classes.
- Managing API authentication securely.
- Implementing custom exceptions.
- Handling network failures and retries.
- Using environment variables.
- Implementing in-memory caching.
- Building command-line applications.
- Building a config-driven Streamlit dashboard UI.
- Separating configuration from code so non-engineers can edit tracked items.
- Handling partial failures gracefully in a user interface.

## Future Improvements

- Automated unit tests.
- Persistent caching.
- Configurable cache expiration.
- Support for additional currency operations.

## Author

**Aayush Modi**

GitHub: [Aayushmodi189](https://github.com/Aayushmodi189)

Project Repository: [Currency Bridge](https://github.com/Aayushmodi189/Currency_Bridge)

---

*Currency Bridge is a learning project focused on making third-party APIs easier to work with through clean, reusable Python code.*
