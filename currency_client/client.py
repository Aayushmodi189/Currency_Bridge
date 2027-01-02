
import requests
import time
import math
from .exceptions import ApiClientError


class CurrencyClient:

    BASE_URL = "https://api.exchangerate.host"
    CACHE_TTL = 300

    def __init__(self, api_key):
        if not api_key:
            raise ApiClientError("API key is missing")

        self.api_key = api_key
        self.session = requests.Session()
        self._cache = {}

    def clear_cache(self):
        self._cache.clear()
    
    def _request(self, endpoint, params=None):

        if params is None:
            params = {}

        params = params.copy()
        params["access_key"] = self.api_key

        # Create a unique cache key for this request
        cache_key = (endpoint, tuple(sorted(params.items())))

        # Check whether a valid cached response exists
        cached = self._cache.get(cache_key)

        if cached:
            expiry_time, cached_data = cached

            if time.monotonic() < expiry_time:
                return cached_data

            # Remove expired cache entry
            del self._cache[cache_key]

        max_retries = 2

        for attempt in range(max_retries + 1):
            try:
                response = self.session.get(
                    f"{self.BASE_URL}/{endpoint}",
                    params=params,
                    timeout=15
                )

                # Retry rate limits and server errors
                if response.status_code == 429 or response.status_code >= 500:
                    if attempt < max_retries:
                        time.sleep(1)
                        continue

                    raise ApiClientError(
                        f"API temporarily unavailable. Status: {response.status_code}"
                    )

                response.raise_for_status()

                data = response.json()

                if not data.get("success", False):
                    error = data.get("error", {})
                    message = error.get("info", "API request failed")
                    raise ApiClientError(message)

                # Store successful response in cache
                expiry_time = time.monotonic() + self.CACHE_TTL
                self._cache[cache_key] = (expiry_time, data)

                return data

            except requests.exceptions.Timeout:
                if attempt < max_retries:
                    time.sleep(1)
                    continue
                raise ApiClientError("Request timed out after retries")

            except requests.exceptions.ConnectionError:
                if attempt < max_retries:
                    time.sleep(1)
                    continue
                raise ApiClientError("Unable to connect after retries")

            except requests.exceptions.HTTPError as error:
                raise ApiClientError(f"HTTP error: {error}")

            except requests.exceptions.JSONDecodeError:
                raise ApiClientError("Invalid JSON response")

    def get_latest_rates(self, base="USD", symbols="INR"):

        if not base or not isinstance(base, str):
            raise ApiClientError("Invalid base currency")

        if not symbols or not isinstance(symbols, str):
            raise ApiClientError("Invalid target currency")

        params = {
            "source": base,
            "currencies": symbols
        }

        data = self._request("live", params)

        source = data["source"]
        quotes = data["quotes"]

        rates = {}

        for symbol in symbols.split(","):
            pair = f"{source}{symbol}"
            rates[symbol] = quotes[pair]

        return {
            "base": source,
            "rates": rates
        }

    def convert(self, amount, base="USD", symbols="INR"):
        if (
            not isinstance(amount, (int, float))
            or isinstance(amount, bool)
            or not math.isfinite(amount)
            or amount <= 0
        ):
            raise ApiClientError("Amount must be a positive finite number")

        result = self.get_latest_rates(base, symbols)

        rates = result["rates"]

        if len(rates) != 1:
            raise ApiClientError("Conversion requires exactly one target currency")

        target = next(iter(rates))
        converted_amount = amount * rates[target]

        return {
            "amount": amount,
            "base": base,
            "target": target,
            "rate": rates[target],
            "converted_amount": round(converted_amount, 2)
        }

    def get_supported_currencies(self):
        data = self._request("list")
        return data["currencies"]
