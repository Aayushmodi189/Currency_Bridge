# Currency Bridge

A Python API wrapper built around ExchangeRate.host that makes retrieving live exchange rates and converting currencies simple and developer-friendly.

## Features

- Retrieve live currency exchange rates.
- Convert amounts between supported currencies.
- Retrieve supported currencies and their names.
- Clean and normalized Python dictionary responses.
- API error and network exception handling.
- Automatic retries for temporary failures.
- Runtime input through an interactive CLI.
- Secure API key management using environment variables.

## Tech Stack

- Python
- Requests
- Python-dotenv
- ExchangeRate.host API

## Project Structure

```text
Currency_Bridge/
├── currency_client/
│   ├── __init__.py
│   ├── client.py
│   └── exceptions.py
├── examples/
│   └── main.py
├── tests/
│   └── test_client.py
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation

Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Currency_Bridge
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## API Configuration

1. Register with ExchangeRate.host and obtain an API key.
2. Create a `.env` file in the project root.
3. Add your API key:

```env
EXCHANGE_RATE_API_KEY=your_api_key_here
```

**Security:** Never commit your `.env` file or expose your API key publicly.

## Usage

Run the interactive CLI:

```bash
python -m examples.main
```

Enter the amount and currency codes when prompted.

Example:

```text
Enter amount: 100
Convert from (e.g. USD): USD
Convert to (e.g. INR): INR
```

## Client Methods

| Method | Description |
|---|---|
| `get_latest_rates(base, symbols)` | Retrieves live exchange rates |
| `convert(amount, base, symbols)` | Converts a currency amount |
| `get_supported_currencies()` | Retrieves supported currencies |

## Error Handling

The wrapper uses a custom `ApiClientError` exception to provide readable errors.

It handles:
- Connection failures
- Request timeouts
- HTTP errors
- Invalid JSON responses
- API-level errors
- Rate limits
- Temporary server failures

Transient failures are retried up to two times.

## Dependencies

See `requirements.txt` for the complete dependency list.

## Project Purpose

This project was developed as part of a learning assignment focused on API integration, Python client development, error handling, authentication, and building reliable developer-friendly wrappers.

## License

Created for educational purposes.