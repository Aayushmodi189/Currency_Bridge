
import os
from dotenv import load_dotenv
from currency_client import CurrencyClient, ApiClientError

load_dotenv()
API_KEY = os.getenv("EXCHANGE_RATE_API_KEY")

try:
    client = CurrencyClient(API_KEY)

    # Retrieve supported currencies
    currencies = client.get_supported_currencies()
    print(f"Loaded {len(currencies)} supported currencies.")

    # Runtime input
    amount = float(input("\nEnter amount: "))
    base = input("Convert from (e.g. USD): ").strip().upper()
    target = input("Convert to (e.g. INR): ").strip().upper()

    # Validate currency codes
    if base not in currencies or target not in currencies:
        raise ApiClientError("Unsupported currency code")

    # Perform conversion
    result = client.convert(amount, base, target)

    print("\n--- Conversion Result ---")
    print(f"{result['amount']} {base} ({currencies[base]})")
    print(f"1 {base} = {result['rate']} {target}")
    print(f"Converted amount: {result['converted_amount']} {target}")

except (ApiClientError, ValueError) as error:
    print("Error:", error)
