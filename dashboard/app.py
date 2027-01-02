
import html
import os
import sys
from pathlib import Path
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv

# Make the project root accessible for imports
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from currency_client import CurrencyClient, ApiClientError
from dashboard.config_loader import load_config


# ---------------------------------------------------------------------------
# Page configuration — full width
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Currency Monitoring Dashboard",
    page_icon="💱",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ---------------------------------------------------------------------------
# Theme detection so the custom styles stay readable in dark and light mode
# ---------------------------------------------------------------------------
try:
    theme_type = st.context.theme.type or "dark"
except Exception:
    theme_type = "dark"

if theme_type == "light":
    palette = {
        "text": "#0f172a",
        "muted": "#64748b",
        "panel": "#f8fafc",
        "border": "#e2e8f0",
        "error": "#b91c1c",
        "alert": "#b45309",
    }
else:
    palette = {
        "text": "#f8fafc",
        "muted": "#94a3b8",
        "panel": "#1e293b",
        "border": "#334155",
        "error": "#f87171",
        "alert": "#fbbf24",
    }


# ---------------------------------------------------------------------------
# Custom CSS — starts at column 0 so Streamlit renders it as real CSS
# ---------------------------------------------------------------------------
CSS_TEMPLATE = """<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
}

/* Hide Streamlit default chrome at the top */
#MainMenu, footer, header { visibility: hidden; }
.stDeployButton { visibility: hidden; }
[data-testid="stToolbar"] { visibility: hidden; }
[data-testid="stDecoration"] { visibility: hidden; }
[data-testid="stStatusWidget"] { visibility: hidden; }

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 3rem;
    max-width: none !important;
    padding-left: 2.5rem;
    padding-right: 2.5rem;
}

.header-title {
    font-size: 2.75rem;
    font-weight: 800;
    color: __TEXT__;
    margin: 0 0 0.25rem 0;
    letter-spacing: -1.5px;
    line-height: 1.1;
}
.header-sub {
    font-size: 1rem;
    color: __MUTED__;
    margin: 0;
    font-weight: 500;
}

.last-updated {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    background: __PANEL__;
    border: 1px solid __BORDER__;
    border-radius: 10px;
    padding: 0.65rem 1rem;
    font-size: 0.9rem;
    color: __TEXT__;
    font-weight: 600;
}
.last-updated .dot {
    width: 8px;
    height: 8px;
    background: #22c55e;
    border-radius: 50%;
    flex-shrink: 0;
}

.section-title {
    font-size: 0.95rem;
    font-weight: 700;
    color: __TEXT__;
    margin: 0 0 1rem 0;
    text-transform: uppercase;
    letter-spacing: 0.6px;
}

.convert-result {
    background: __PANEL__;
    border: 1px solid __BORDER__;
    border-radius: 12px;
    padding: 1.5rem;
    margin-top: 1rem;
    text-align: center;
}
.convert-result .big {
    font-size: 2.75rem;
    font-weight: 800;
    color: __TEXT__;
    line-height: 1;
}
.convert-result .small {
    font-size: 0.9rem;
    color: __MUTED__;
    margin-top: 0.5rem;
}
.convert-result .rate {
    font-size: 0.95rem;
    color: __MUTED__;
    margin-top: 0.75rem;
}

.error-inline {
    color: __ERROR__;
    font-size: 0.85rem;
    margin-top: 0.3rem;
    font-weight: 500;
}

.rates-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.95rem;
    border: 1px solid __BORDER__;
    border-radius: 8px;
    overflow: hidden;
}
.rates-table th {
    text-align: left;
    padding: 0.75rem 1rem;
    font-size: 0.72rem;
    text-transform: uppercase;
    letter-spacing: 0.6px;
    color: __MUTED__;
    background: __PANEL__;
    border-bottom: 1px solid __BORDER__;
}
.rates-table td {
    padding: 0.75rem 1rem;
    border-bottom: 1px solid __BORDER__;
    color: __TEXT__;
    font-weight: 500;
}
.rates-table tr:last-child td {
    border-bottom: none;
}
.rates-table tr.alert-row td {
    background: rgba(245, 158, 11, 0.15);
    color: __ALERT__;
    font-weight: 700;
}
.rates-table tr.alert-row td:first-child {
    border-left: 3px solid __ALERT__;
}
.alert-badge {
    color: __ALERT__;
    font-weight: 700;
    margin-left: 0.35rem;
}
.alert-note {
    color: __ALERT__;
    font-size: 0.8rem;
    margin-top: 0.6rem;
    font-weight: 500;
}

.footer {
    margin-top: 3rem;
    padding-top: 1.5rem;
    border-top: 1px solid __BORDER__;
    color: __MUTED__;
    font-size: 0.75rem;
    text-align: center;
}

[data-testid="stDataFrame"] {
    border: 1px solid __BORDER__;
    border-radius: 8px;
}
</style>"""

for key, value in palette.items():
    CSS_TEMPLATE = CSS_TEMPLATE.replace(f"__{key.upper()}__", value)

st.markdown(CSS_TEMPLATE, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Load configuration
# ---------------------------------------------------------------------------
CONFIG_PATH = Path(__file__).resolve().parent / "config.json"

try:
    config = load_config(CONFIG_PATH)

except (FileNotFoundError, ValueError) as error:
    st.error(f"Configuration error: {error}")
    st.stop()


# ---------------------------------------------------------------------------
# API key and client
# ---------------------------------------------------------------------------
load_dotenv(PROJECT_ROOT / ".env")
api_key = os.getenv("EXCHANGE_RATE_API_KEY")

if not api_key:
    st.error("API key not found. Check your .env file.")
    st.stop()


@st.cache_resource
def get_client(api_key: str):
    return CurrencyClient(api_key)


client = get_client(api_key)


# ---------------------------------------------------------------------------
# Configuration values
# ---------------------------------------------------------------------------
base_currency = config["base_currency"]
tracked_currencies = config["tracked_currencies"]
decimal_places = config["decimal_places"]

# Optional per-item alert thresholds, e.g. {"INR": 90.0, "EUR": 0.9}
raw_thresholds = config.get("alert_thresholds", {}) or {}
alert_thresholds = {}
if isinstance(raw_thresholds, dict):
    for symbol, value in raw_thresholds.items():
        try:
            alert_thresholds[symbol] = float(value)
        except (TypeError, ValueError):
            pass

config_signature = (
    base_currency,
    tuple(tracked_currencies),
    decimal_places,
)

config_changed = (
    st.session_state.get("config_signature") != config_signature
)


# ---------------------------------------------------------------------------
# Refresh handling
# The button uses a callback so the fresh data + timestamp are ready
# BEFORE the header is rendered in the same rerun.
# ---------------------------------------------------------------------------
def request_refresh():
    st.session_state["refresh_requested"] = True


refresh_requested = st.session_state.get("refresh_requested", False)
if refresh_requested:
    st.session_state["refresh_requested"] = False


# ---------------------------------------------------------------------------
# Auto-reload when config.json is edited (no code changes needed)
# Checks the file's modification time every 2 seconds and reruns the app
# only when the file actually changes.
# ---------------------------------------------------------------------------
@st.fragment(run_every=2)
def watch_config_file():
    try:
        mtime = CONFIG_PATH.stat().st_mtime
    except OSError:
        return

    previous = st.session_state.get("config_mtime")
    if previous is None:
        st.session_state["config_mtime"] = mtime
    elif previous != mtime:
        st.session_state["config_mtime"] = mtime
        st.rerun()


watch_config_file()


# ---------------------------------------------------------------------------
# Fetch tracked currency rates (per-item error handling preserved)
# ---------------------------------------------------------------------------
if (
    "dashboard_rows" not in st.session_state
    or refresh_requested
    or config_changed
):

    if refresh_requested:
        client.clear_cache()

    rows = []

    for currency in tracked_currencies:

        try:
            result = client.get_latest_rates(
                base_currency,
                currency
            )

            rate = result["rates"][currency]

            rows.append({
                "Currency Pair": f"{base_currency}/{currency}",
                "Exchange Rate": f"{rate:.{decimal_places}f}",
                "Status": "Success",
                "_currency": currency,
                "_rate": rate,
                "_error": None,
            })

        except (ApiClientError, KeyError, ValueError) as error:

            rows.append({
                "Currency Pair": f"{base_currency}/{currency}",
                "Exchange Rate": "-",
                "Status": f"Error: {error}",
                "_currency": currency,
                "_rate": None,
                "_error": str(error),
            })

    st.session_state.dashboard_rows = rows
    st.session_state.config_signature = config_signature

    st.session_state.last_updated = (
        datetime.now()
        .astimezone()
        .strftime("%d %b %Y, %I:%M:%S %p %Z")
    )


# ---------------------------------------------------------------------------
# Header: big title left, refresh button + last updated on the right
# ---------------------------------------------------------------------------
h_left, h_right = st.columns([4, 1])

with h_left:
    st.markdown(
        f'<h1 class="header-title">{config["dashboard_title"]}</h1>'
        f'<p class="header-sub">{config["client_name"]} &nbsp;•&nbsp; '
        f'Base: {base_currency}</p>',
        unsafe_allow_html=True,
    )

with h_right:
    st.button(
        "🔄 Refresh data",
        type="primary",
        use_container_width=True,
        on_click=request_refresh,
    )
    st.markdown(
        f'<div class="last-updated" style="margin-top: 0.75rem;">'
        f'<span class="dot"></span>'
        f'Last updated: {st.session_state.get("last_updated", "—")}'
        f'</div>',
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Currency options (deduplicated, base first)
# ---------------------------------------------------------------------------
currency_options = [base_currency]
for currency in tracked_currencies:
    if currency != base_currency and currency not in currency_options:
        currency_options.append(currency)

if len(currency_options) < 2:
    currency_options.append(base_currency)


# ---------------------------------------------------------------------------
# Main layout: Converter left, Table right
# ---------------------------------------------------------------------------
left_col, right_col = st.columns([1, 1], gap="large")


# ============================
# LEFT: Currency Converter
# ============================
with left_col:
    st.markdown('<div class="section-title">Currency Converter</div>', unsafe_allow_html=True)

    amount = st.number_input(
        "Amount",
        min_value=0.0,
        value=100.0,
        step=1.0,
        format="%.2f",
    )

    f_col, t_col = st.columns(2)

    with f_col:
        from_currency = st.selectbox(
            "From",
            options=currency_options,
            index=0,
        )

    with t_col:
        default_to = (
            tracked_currencies[0]
            if tracked_currencies and tracked_currencies[0] in currency_options
            else currency_options[1]
        )
        to_currency = st.selectbox(
            "To",
            options=currency_options,
            index=currency_options.index(default_to),
        )

    convert_clicked = st.button("Convert", type="primary", use_container_width=True)

    if convert_clicked:
        if from_currency == to_currency:
            st.info("Select two different currencies.")
        else:
            try:
                conversion = client.convert(amount, from_currency, to_currency)
                st.markdown(
                    f'<div class="convert-result">'
                    f'<div class="big">{conversion["converted_amount"]:,.{decimal_places}f}</div>'
                    f'<div class="small">{to_currency}</div>'
                    f'<div class="rate">'
                    f'{amount:,.2f} {from_currency} = '
                    f'{conversion["converted_amount"]:,.{decimal_places}f} {to_currency}<br>'
                    f'Rate: 1 {from_currency} = '
                    f'{conversion["rate"]:.{decimal_places}f} {to_currency}'
                    f'</div></div>',
                    unsafe_allow_html=True,
                )
            except (ApiClientError, KeyError, ValueError) as error:
                st.error(f"Conversion failed: {error}")


# ============================
# RIGHT: Tracked Rates Table
# ============================
with right_col:
    st.markdown('<div class="section-title">Tracked Rates</div>', unsafe_allow_html=True)

    rows = st.session_state.dashboard_rows

    if rows:
        table_parts = [
            '<table class="rates-table">',
            '<thead><tr><th>Currency Pair</th><th>Exchange Rate</th></tr></thead>',
            '<tbody>',
        ]
        any_alert = False

        for row in rows:
            threshold = alert_thresholds.get(row.get("_currency"))
            is_alert = (
                row.get("_rate") is not None
                and threshold is not None
                and row["_rate"] > threshold
            )
            if is_alert:
                any_alert = True

            row_class = "alert-row" if is_alert else ""
            pair_text = html.escape(str(row["Currency Pair"]))
            rate_text = html.escape(str(row["Exchange Rate"]))

            badge = ""
            if is_alert:
                badge = (
                    f'<span class="alert-badge" '
                    f'title="Above alert threshold ({threshold:.{decimal_places}f})">⚠</span>'
                )

            table_parts.append(
                f'<tr class="{row_class}">'
                f'<td>{pair_text}</td>'
                f'<td>{rate_text}{badge}</td>'
                f'</tr>'
            )

        table_parts.append("</tbody></table>")
        st.markdown("".join(table_parts), unsafe_allow_html=True)

        if any_alert:
            st.markdown(
                '<div class="alert-note">⚠ Highlighted rows exceed their configured alert threshold.</div>',
                unsafe_allow_html=True,
            )

        for row in rows:
            if row["_error"]:
                st.markdown(
                    f'<div class="error-inline">⚠️ {html.escape(str(row["Currency Pair"]))}: '
                    f'{html.escape(str(row["_error"]))}</div>',
                    unsafe_allow_html=True,
                )
    else:
        st.info("No currencies configured. Edit config.json to add currencies.")


# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.markdown(
    '<div class="footer">Currency Bridge Dashboard &nbsp;•&nbsp; Powered by ExchangeRate.host</div>',
    unsafe_allow_html=True,
)
