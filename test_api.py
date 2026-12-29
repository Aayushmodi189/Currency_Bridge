
import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("EXCHANGE_RATE_API_KEY")

BASE_URL = "https://api.exchangerate.host/live"

params = {
    "access_key": API_KEY,
    "base": "USD",
    "symbols": "INR"
}

response = requests.get(BASE_URL, params=params, timeout=15)

print("Status Code:", response.status_code)

data = response.json()

print(json.dumps(data, indent=4))
