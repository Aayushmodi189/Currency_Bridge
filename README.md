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

## Project Structure

```text
Currency_Bridge/
│
├── currency_client/
│   ├── __init__.py
│   ├── client.py
│   └── exceptions.py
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
