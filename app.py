import math
import requests
import pandas as pd
import streamlit as st

# Read-only public market scanner. No credentials and no order-placement code.
API_BASE = "https://api.elections.kalshi.com/trade-api/v2"

st.set_page_config(page_title="Kalshi AI — Market Scanner", page_icon="📊", layout="wide")
st.title("📊 Kalshi AI — Market Scanner")
st.caption("Milestone 1: read-only market discovery. This app does not place trades or provide financial advice.")

@st.cache_data(ttl=60)
def fetch_markets(limit: int = 100, cursor: str | None = None):
    params = {"status": "open", "limit": limit}
    if cursor:
        params["cursor"] = cursor
    response = requests.get(f"{API_BASE}/markets", params=params, timeout=20)
    response.raise_for_status()
    return response.json()

def dollars(cents):
    if cents is None:
        return None
    try:
        return float(cents) / 100
    except (TypeError, ValueError):
        return None

def first_value(row, *keys):
    for key in keys:
        value = row.get(key)
        if value is not None:
            return value
    return None

with st.sidebar:
    st.header("Scanner settings")
    page_limit = st.slider("Markets to load", min_value=20, max_value=200, value=100, step=20)
    min_volume = st.number_input("Minimum volume (contracts)", min_value=0, value=0, step=10)
    search = st.text_input("Search markets", placeholder="e.g. inflation, election, temperature")
    st.caption("Refreshes cached public data every 60 seconds.")
    refresh = st.button("Refresh data")

if refresh:
    st.cache_data.clear()

try:
    payload = fetch_markets(page_limit)
    markets = payload.get("markets", [])
except requests.RequestException as exc:
    st.error(f"Couldn't reach the Kalshi public API: {exc}")
    st.info("Check your internet connection and try again.")
    st.stop()

rows = []
for market in markets:
    yes_bid = first_value(market, "yes_bid", "yes_bid_dollars")
    yes_ask = first_value(market, "yes_ask", "yes_ask_dollars")
    volume = first_value(market, "volume", "volume_fp") or 0
    open_interest = first_value(market, "open_interest", "open_interest_fp") or 0
    title = first_value(market, "title", "subtitle") or market.get("ticker", "Untitled market")
    ticker = market.get("ticker", "")
    rows.append({
        "Market": title,
        "Ticker": ticker,
        "YES bid": dollars(yes_bid) if isinstance(yes_bid, (int, float)) else yes_bid,
        "YES ask": dollars(yes_ask) if isinstance(yes_ask, (int, float)) else yes_ask,
        "Volume": volume,
        "Open interest": open_interest,
        "Close time": market.get("close_time", ""),
        "Category": market.get("category", ""),
    })

df = pd.DataFrame(rows)
if df.empty:
    st.warning("No open markets were returned. Try refreshing.")
    st.stop()

df["Volume_num"] = pd.to_numeric(df["Volume"], errors="coerce").fillna(0)
df = df[df["Volume_num"] >= min_volume]
if search.strip():
    mask = df["Market"].str.contains(search, case=False, na=False) | df["Ticker"].str.contains(search, case=False, na=False)
    df = df[mask]

c1, c2, c3 = st.columns(3)
c1.metric("Markets loaded", len(markets))
c2.metric("Markets after filters", len(df))
c3.metric("Data mode", "Read only")

st.subheader("Open markets")
display_cols = ["Market", "Ticker", "YES bid", "YES ask", "Volume", "Open interest", "Close time", "Category"]
st.dataframe(df[display_cols], use_container_width=True, hide_index=True)

st.subheader("What happens next?")
st.markdown("""
1. Verify market data and normalize prices/fees.
2. Save snapshots over time so we can evaluate historical market movement.
3. Add probability estimates and a paper-trading ledger.
4. Only after rigorous testing, consider a manual-approval order workflow.
""")
st.warning("A market price is not a guaranteed true probability. Do not trade based on this first scanner.")
