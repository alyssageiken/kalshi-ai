# Kalshi AI — Starter Market Scanner

This is the first milestone: a **read-only** dashboard that retrieves a page of open Kalshi markets from the public Trade API.

## Safety by design
- No API keys are requested or stored.
- No order placement, cancellation, or account access.
- No AI-generated trade recommendations yet.
- Public API data and field formats can change; verify against the official docs.

## Easiest way to run it

### Option A: Streamlit Community Cloud (browser-based)
1. Create a GitHub account if you don't have one.
2. Create a new **private** GitHub repository named `kalshi-ai-starter`.
3. Upload `app.py`, `requirements.txt`, and `README.md`.
4. In Streamlit Community Cloud, choose **New app**, connect the repository, and select `app.py`.
5. Deploy. The dashboard will open in your browser.

### Option B: Run on your computer
1. Install Python 3.11 or newer.
2. Open Terminal in this folder.
3. Create a virtual environment:
   - macOS/Linux: `python3 -m venv .venv && source .venv/bin/activate`
   - Windows: `py -m venv .venv` then `.venv\\Scripts\\activate`
4. Install packages: `pip install -r requirements.txt`
5. Start the app: `streamlit run app.py`

## Notes
- API base URL currently used: `https://api.elections.kalshi.com/trade-api/v2`
- The app requests `GET /markets?status=open&limit=...`.
- This is an initial prototype, not a production trading system.
- Next milestone: paginate through markets, persist snapshots, normalize cents vs dollar-string fields, and test API responses against current Kalshi documentation.
