import json

def load_config(path):
    try:
        with open(path, "r", encoding="utf-8") as file:
            config = json.load(file)

    except FileNotFoundError:
        raise FileNotFoundError(f"Configuration file not found: {path}")

    except json.JSONDecodeError as error:
        raise ValueError(f"Invalid JSON configuration: {error}")

    required_keys = [
        "client_name",
        "dashboard_title",
        "base_currency",
        "tracked_currencies",
        "refresh_interval",
        "decimal_places",
        "show_last_updated"
    ]

    for key in required_keys:
        if key not in config:
            raise ValueError(f"Missing required configuration key: '{key}'")

    return config