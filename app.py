
import requests
import pandas as pd
import streamlit as st

API_BASE = "https://api.elections.kalshi.com/trade-api/v2"

st.set_page_config(
    page_title="Kalshi AI — Market Scanner",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Kalshi AI — Market Scanner")
st.caption("Milestone 1: Live public market discovery. Read-only mode.")

# -----------------------------
# DATA FUNCTIONS
# -----------------------------

@st.cache_data(ttl=60)
def fetch_markets(limit=100):
    response = requests.get(
        f"{API_BASE}/markets",
        params={"status": "open", "limit": limit},
        timeout=30
    )
    response.raise_for_status()
    return response.json()


def parse_number(value):
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (ValueError, TypeError):
        return None


def parse_price(market, dollar_field, legacy_field):
    # New API: dollar-denominated string, e.g. "0.4500"
    value = market.get(dollar_field)
    if value is not None:
        return parse_number(value)

    # Legacy API: integer cents, e.g. 45
    value = parse_number(market.get(legacy_field))
    if value is not None:
        return value / 100

    return None


def get_category(market):
    category = market.get("category")

    if category:
        return category

    tags = market.get("tags", [])

    if isinstance(tags, list) and tags:
        return ", ".join(str(tag) for tag in tags)

    return "Uncategorized"


# -----------------------------
# SIDEBAR
# -----------------------------

with st.sidebar:
    st.header("Scanner Settings")

    page_limit = st.slider(
        "Markets to load",
        20, 200, 100, 20
    )

    min_volume = st.number_input(
        "Minimum volume",
        min_value=0,
        value=0,
        step=10
    )

    search = st.text_input(
        "Search markets",
        placeholder="Bitcoin, elections, sports..."
    )

    if st.button("🔄 Refresh data"):
        st.cache_data.clear()
        st.rerun()

# -----------------------------
# FETCH DATA
# -----------------------------

try:
    payload = fetch_markets(page_limit)
    markets = payload.get("markets", [])

except requests.RequestException as exc:
    st.error(f"Kalshi API connection failed: {exc}")
    st.stop()

except Exception as exc:
    st.error(f"Unexpected error: {exc}")
    st.stop()

if not markets:
    st.warning("No markets returned by Kalshi.")
    st.stop()

# -----------------------------
# PROCESS MARKETS
# -----------------------------

rows = []

for market in markets:

    yes_bid = parse_price(
        market, "yes_bid_dollars", "yes_bid"
    )

    yes_ask = parse_price(
        market, "yes_ask_dollars", "yes_ask"
    )

    last_price = parse_price(
        market, "last_price_dollars", "last_price"
    )

    volume = parse_number(
        market.get("volume_fp", market.get("volume"))
    )

    open_interest = parse_number(
        market.get(
            "open_interest_fp",
            market.get("open_interest")
        )
    )

    rows.append({
        "Market": market.get("title") or market.get("ticker", "Unknown"),
        "Ticker": market.get("ticker", ""),
        "YES Bid ($)": yes_bid,
        "YES Ask ($)": yes_ask,
        "Last Price ($)": last_price,
        "Volume": volume,
        "Open Interest": open_interest,
        "Category": get_category(market),
        "Close Time": market.get("close_time", ""),
        "Status": market.get("status", "")
    })

df = pd.DataFrame(rows)

# -----------------------------
# FILTERS
# -----------------------------

df["Volume"] = pd.to_numeric(
    df["Volume"], errors="coerce"
).fillna(0)

filtered = df[df["Volume"] >= min_volume].copy()

if search.strip():
    mask = (
        filtered["Market"].str.contains(
            search, case=False, na=False
        )
        |
        filtered["Ticker"].str.contains(
            search, case=False, na=False
        )
        |
        filtered["Category"].str.contains(
            search, case=False, na=False
        )
    )

    filtered = filtered[mask]

# -----------------------------
# DASHBOARD METRICS
# -----------------------------

c1, c2, c3, c4 = st.columns(4)

c1.metric("Markets Loaded", len(markets))
c2.metric("Markets Displayed", len(filtered))
c3.metric(
    "Total Volume",
    f"{df['Volume'].sum():,.0f}"
)
c4.metric(
    "Categories",
    df["Category"].nunique()
)

# -----------------------------
# MARKET TABLE
# -----------------------------

st.subheader("🌎 Live Kalshi Markets")

st.dataframe(
    filtered,
    use_container_width=True,
    hide_index=True,
    column_config={
        "YES Bid ($)": st.column_config.NumberColumn(
            format="$%.4f"
        ),
        "YES Ask ($)": st.column_config.NumberColumn(
            format="$%.4f"
        ),
        "Last Price ($)": st.column_config.NumberColumn(
            format="$%.4f"
        ),
        "Volume": st.column_config.NumberColumn(
            format="%.0f"
        ),
        "Open Interest": st.column_config.NumberColumn(
            format="%.0f"
        )
    }
)

# -----------------------------
# CATEGORY BREAKDOWN
# -----------------------------

st.subheader("📂 Market Categories")

category_counts = (
    filtered["Category"]
    .value_counts()
    .rename_axis("Category")
    .reset_index(name="Markets")
)

st.dataframe(
    category_counts,
    use_container_width=True,
    hide_index=True
)

# -----------------------------
# DIAGNOSTICS
# -----------------------------

with st.expander("🔧 API Diagnostics"):
    st.write("API connection: Successful")
    st.write("Markets returned:", len(markets))
    st.write("Available fields:")

    st.write(list(markets[0].keys()))

    st.write("Sample market response:")

    st.json(markets[0])

    st.write("Markets with missing YES bids:",
             int(df["YES Bid ($)"].isna().sum()))

    st.write("Markets with missing categories:",
             int((df["Category"] == "Uncategorized").sum()))

# -----------------------------
# NEXT MILESTONES
# -----------------------------

st.subheader("🚀 Development Roadmap")

st.markdown("""
1. ✅ Public Kalshi market connection
2. 🔄 Market data normalization
3. ⬜ Historical price tracking
4. ⬜ AI probability estimation
5. ⬜ Market edge detection
6. ⬜ Paper trading and performance tracking
7. ⬜ Risk controls and manual trade approval
""")

st.warning(
    "Market prices are not guaranteed probabilities. "
    "This scanner does not execute trades."
)
