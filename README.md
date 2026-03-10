# 𒀭𒂗𒆠 ENKI INTELLIGENCE V1

> *Enki held all knowledge in the deep water beneath reality. Depth is the moat.*

Live market intelligence dashboard powered by **Claude AI + yfinance**.  
Built by Kaiser | uncrownedkaiser

---

## What It Does

Three integrated intelligence modules in one dashboard:

| Module | Description |
|--------|-------------|
| **📡 Ticker Intel** | Candlestick chart + AI sentiment score + signals/risks + fundamentals + live news |
| **🌐 Sector Pulse** | Macro sector analysis — direction, score, tailwinds/headwinds, tickers to watch, 3–6M outlook |
| **🔬 Deep Dive** | Full AI equity report: business overview, financial health, recent developments, bull/bear case, verdict |

---

## Tech Stack

- **Frontend**: Streamlit
- **AI Layer**: Anthropic Claude (`claude-sonnet-4-20250514`) with live `web_search` tool
- **Market Data**: `yfinance` (free, no key needed)
- **Charts**: Plotly
- **Deploy**: Streamlit Cloud (free tier, public URL)

---

## Local Setup

```bash
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
# Edit secrets.toml with your Anthropic API key
streamlit run app.py
```

You can also enter your key directly in the app sidebar.

---

## Deploy to Streamlit Cloud

1. Push repo to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io) → Deploy → select `app.py`
3. App settings → Secrets → add `ANTHROPIC_API_KEY = "sk-ant-..."`
4. Live at `https://YOUR_APP.streamlit.app` ✓

---

## Project Structure

```
enki_v1/
├── app.py                    # Main Streamlit app (3 tabs)
├── requirements.txt
├── .gitignore
├── .streamlit/
│   ├── config.toml           # Dark gold theme
│   └── secrets.toml.example
└── modules/
    ├── market_data.py        # yfinance layer
    └── intelligence.py       # Claude AI layer
```

---

## V2 Roadmap

- [ ] Multi-ticker watchlist / portfolio view  
- [ ] Scheduled email digest  
- [ ] Ticker vs ticker comparison  
- [ ] Earnings calendar + pre/post analysis  
- [ ] Export reports to PDF  

---

*𒀭𒂗𒆠 · Enki Intelligence V1 · Part of Project Gilgamesh · Not financial advice*
